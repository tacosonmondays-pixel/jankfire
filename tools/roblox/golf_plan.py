"""Top-down plan sheet of the SLAP GOLF wing course (golf_course.json).
usage: py tools/roblox/golf_plan.py <out.png>"""
import json, math, sys, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'golf_course.json')))
S = 7.0           # px per stud
M = 60            # margin
HX, HZ = D['hall']['x'], D['hall']['z']
W = int((HX[1] - HX[0]) * S + 2 * M)
H = int((HZ[1] - HZ[0]) * S + 2 * M)
LEG = 560
img = Image.new('RGB', (W + LEG, H + 70 + 190), (238, 235, 228))
g = ImageDraw.Draw(img, 'RGBA')
F = lambda n, b=False: ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib.ttf' if b else 'segoeui.ttf'), n)

def P(x, z):  # wing (x east, z north) -> image (north up)
    return (M + (x - HX[0]) * S, 70 + M + (HZ[1] - z) * S)
def R(r, **kw):
    x0, x1, z0, z1 = r
    a, b = P(x0, z1), P(x1, z0)
    g.rectangle([a, b], **kw)

LAWN, LAWN2, SAND, WATER = (128, 152, 106), (117, 141, 97), (214, 196, 150), (92, 140, 176)
RAIL, INK, SOFT = (120, 92, 62), (40, 42, 48), (110, 112, 118)
ACC = {'bank': (196, 120, 60), 'bump': (210, 82, 70), 'belt': (90, 96, 108), 'spin': (176, 138, 94), 'slide': (150, 100, 160),
       'vent': (80, 160, 200), 'tp': (120, 90, 210)}

g.text((M, 18), 'SLAP GOLF WING - THE GRAND - plan (top down, 1 square = 10 studs)', fill=INK, font=F(26, True))
# the hall, the grid
R([HX[0], HX[1], HZ[0], HZ[1]], fill=(222, 218, 210), outline=INK, width=4)
for x in range(HX[0], HX[1] + 1, 10):
    g.line([P(x, HZ[0]), P(x, HZ[1])], fill=(0, 0, 0, 18))
for z in range(HZ[0] + 5, HZ[1] + 1, 10):
    g.line([P(HX[0], z), P(HX[1], z)], fill=(0, 0, 0, 18))
# the door, the clubhouse, the gallery, the stairs
dr = D['hall']['door']
g.line([P(dr['x'], dr['z'][0]), P(dr['x'], dr['z'][1])], fill=(238, 235, 228), width=8)
g.text((P(-60, -5)[0] - 52, P(-60, -5)[1] - 10), 'DOOR', fill=INK, font=F(14, True))
g.text((P(-60, -5)[0] - 58, P(-60, -5)[1] + 6), 'from the\nlounge bar', fill=SOFT, font=F(11))
R(D['clubhouse'], fill=(205, 198, 186), outline=SOFT, width=2)
c = P(-53, -4); g.text((c[0] - 30, c[1] - 30), 'CLUB-\nHOUSE', fill=INK, font=F(15, True))
g.text((c[0] - 34, c[1] + 14), 'play prompt\nscorecard\nleaderboard', fill=SOFT, font=F(11))
mz = D['mezz']
R(mz['rect'], fill=(200, 194, 184), outline=INK, width=3)
x0, x1, z0, z1 = mz['rect']
for k in range(int((x1 - x0 + z1 - z0) / 3)):
    a = k * 3
    g.line([P(x0 + max(0, a - (z1 - z0)), z0 + min(a, z1 - z0)), P(x0 + min(a, x1 - x0), z0 + max(0, a - (x1 - x0)))], fill=(0, 0, 0, 22))
g.text((P(x0 + 1, 29)[0], P(x0 + 1, 29)[1] + 2), 'GALLERY  +12', fill=INK, font=F(13, True))
st = mz['stairs']; R(st, fill=(190, 184, 172), outline=SOFT)
for z in range(st[2], st[3], 2): g.line([P(st[0], z), P(st[1], z)], fill=SOFT)
g.text((P(st[1] + 1, 50)[0], P(st[1] + 1, 50)[1]), 'stairs up', fill=SOFT, font=F(11))

def arrow(a, b, col, w=3, head=10):
    g.line([a, b], fill=col, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-1, 1):
        g.line([b, (b[0] - head * math.cos(ang + s * 0.45), b[1] - head * math.sin(ang + s * 0.45))], fill=col, width=w)

def dashed(pts, col, w=2, on=8, off=6):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay); t = 0
        while t < L:
            t2 = min(L, t + on)
            g.line([(ax + (bx - ax) * t / L, ay + (by - ay) * t / L), (ax + (bx - ax) * t2 / L, ay + (by - ay) * t2 / L)], fill=col, width=w)
            t += on + off

for h in D['holes']:
    for r in h['lawn']:
        hi = r[4] > 5
        R(r[:4], fill=LAWN2 if hi else LAWN, outline=RAIL, width=3)
        if hi: R(r[:4], outline=(255, 255, 255), width=1)
    for r in h.get('sand', []): R(r, fill=SAND, outline=(170, 150, 110))
    for r in h.get('water', []): R(r[:4], fill=WATER + (210,), outline=(60, 100, 130))
    for r in h.get('walls', []): R(r[:4], fill=RAIL)
    if 'gap' in h:
        R(h['gap'], fill=(60, 64, 72, 140)); a = P((h['gap'][0] + h['gap'][1]) / 2, (h['gap'][2] + h['gap'][3]) / 2)
        g.text((a[0] - 34, a[1] - 8), 'GAP (water below)', fill=(255, 255, 255), font=F(11, True))
    if 'ramp' in h:
        x0, x1, za, zb, y0, y1 = h['ramp']
        R([x0, x1, min(za, zb), max(za, zb)], fill=(150, 170, 120), outline=RAIL)
        arrow(P((x0 + x1) / 2, za), P((x0 + x1) / 2, zb), INK, 2, 6)
    if 'bank' in h:
        b = h['bank']; cx, cz = b['c']
        for r in range(int(b['flat']), int(b['r1']) + 1):
            t = (r - b['flat']) / max(1, b['r1'] - b['flat'])
            col = tuple(int(LAWN[i] * (1 - t) + ACC['bank'][i] * t) for i in range(3))
            bb = [P(cx - r, cz + r), P(cx + r, cz - r)]
            g.arc(bb, start=-90, end=90, fill=col, width=int(S) + 1)
        g.arc([P(cx - b['r1'], cz + b['r1']), P(cx + b['r1'], cz - b['r1'])], start=-90, end=90, fill=RAIL, width=4)
        g.text((P(cx + 2, cz)[0], P(cx + 2, cz)[1] - 8), 'BANKED', fill=INK, font=F(11, True))
    for x, z, r in h.get('bumpers', []):
        a, b2 = P(x - r, z + r), P(x + r, z - r)
        g.ellipse([a, b2], fill=ACC['bump'], outline=(255, 255, 255), width=2)
    for x0, x1, z0, z1, dx, dz, v in h.get('belts', []):
        R([x0, x1, z0, z1], fill=ACC['belt'] + (230,))
        for zz in range(int(z0) + 3, int(z1) - 1, 5):
            m = P((x0 + x1) / 2, zz); arrow((m[0], m[1] - dz * 9), (m[0], m[1] + dz * 9), (240, 240, 240), 2, 6)
    for li, side, a0, a1 in h.get('gaps', []):
        r = h['lawn'][li - 1]
        if side in 'ns':
            zz = r[3] if side == 'n' else r[2]; g.line([P(a0, zz), P(a1, zz)], fill=(30, 30, 36), width=8)
            g.text((P(a0, zz)[0], P(a0, zz)[1] + 6), 'drop: out (+1)', fill=INK, font=F(11, True))
    for x, z, L, w, ph in h.get('spinners', []):
        a = 0.5 + ph
        g.line([P(x - L / 2 * math.cos(a), z - L / 2 * math.sin(a)), P(x + L / 2 * math.cos(a), z + L / 2 * math.sin(a))], fill=ACC['spin'], width=7)
        g.ellipse([P(x - 1.1, z + 1.1), P(x + 1.1, z - 1.1)], fill=INK)
        bb = [P(x - L / 2 - 1.2, z + L / 2 + 1.2), P(x + L / 2 + 1.2, z - L / 2 - 1.2)]
        g.arc(bb, start=20, end=80, fill=ACC['spin'], width=3)
        e = (bb[0][0] + (bb[1][0] - bb[0][0]) * (0.5 + 0.5 * math.cos(math.radians(80 if w < 0 else 20))), bb[0][1] + (bb[1][1] - bb[0][1]) * (0.5 + 0.5 * math.sin(math.radians(80 if w < 0 else 20))))
        g.ellipse([e[0] - 4, e[1] - 4, e[0] + 4, e[1] + 4], fill=ACC['spin'])
    for x, gapw, trav, per, ph in h.get('sliders', []):
        z0, z1 = h['lawn'][0][2], h['lawn'][0][3]
        g.line([P(x, z0), P(x, z1)], fill=ACC['slide'], width=7)
        m = (z0 + z1) / 2 + (z1 - z0) / 4 * (1 if ph < 0.25 else -1)
        g.line([P(x, m - gapw / 2), P(x, m + gapw / 2)], fill=LAWN, width=9)
        arrow(P(x + 2, m - 4), P(x + 2, m + 4), ACC['slide'], 2, 6); arrow(P(x + 2, m + 4), P(x + 2, m - 4), ACC['slide'], 2, 6)
    for v in h.get('vents', []):
        x0, x1, z0, z1 = v['r']
        R([x0, x1, z0, z1], fill=ACC['vent'] + (200,), outline=(40, 90, 120), width=2)
        for xx in range(int(x0) + 1, int(x1), 2): g.line([P(xx, z0 + 0.5), P(xx, z1 - 0.5)], fill=(40, 90, 120, 160))
        g.text((P(x0, z1)[0] + 4, P(x0, z1)[1] + 4), 'VENTS\nup +12', fill=(255, 255, 255), font=F(11, True))
    for tp in h.get('teleports', []):
        (ix, iy, iz), (ox, oy, oz) = tp['i'], tp['o']
        for (x, z, lab) in ((ix, iz, 'IN'), (ox, oz, 'OUT')):
            a, b2 = P(x - 2.2, z + 2.2), P(x + 2.2, z - 2.2)
            g.ellipse([a, b2], fill=ACC['tp'] + (90,), outline=ACC['tp'], width=3)
        dashed([P(ix, iz), P(ox, oz)], ACC['tp'] + (120,), 2)
    # one good shot: a dashed white line with an arrow (the vents' rise and the gates' jump drawn as the plan sees them)
    for pl in h.get('shot', []):
        pts = [P(x, z) for x, z in pl]
        dashed(pts, (255, 255, 255, 235), 3, 7, 5)
        if len(pts) >= 2: arrow(pts[-2], pts[-1], (255, 255, 255), 3, 9)
    # the tee, the cup, the line
    tx, ty, tz = h['tee']; cx, cy, cz = h['cup']
    a = P(tx, tz); g.ellipse([a[0] - 11, a[1] - 11, a[0] + 11, a[1] + 11], fill=(250, 250, 250), outline=INK, width=2)
    t = str(h['n']); g.text((a[0] - (4 if len(t) == 1 else 8), a[1] - 10), t, fill=INK, font=F(15, True))
    b2 = P(cx, cz); g.ellipse([b2[0] - 6, b2[1] - 6, b2[0] + 6, b2[1] + 6], fill=(28, 30, 36))
    g.line([b2, (b2[0], b2[1] - 22)], fill=INK, width=2); g.polygon([(b2[0], b2[1] - 22), (b2[0] + 13, b2[1] - 17), (b2[0], b2[1] - 12)], fill=(255, 196, 61))
    g.text((b2[0] + 8, b2[1] + 2), 'par %d' % h['par'], fill=INK, font=F(11, True))

# the open corner: seats looking over the course
a = P(2, 50); g.text((a[0], a[1]), "SEATS (watch from here)", fill=SOFT, font=F(12, True))
for x in (6, 14, 22): R([x, x + 6, 40, 42], fill=(150, 120, 90))
# scale bar
a = P(HX[1] - 10, HZ[0] - 3); g.line([a, (a[0] + 10 * S, a[1])], fill=INK, width=3); g.text((a[0], a[1] + 4), '10 studs', fill=INK, font=F(11))
# a side view along hole 7 (z 23): ground lane, the vents' lift, the gallery
SX0, SY0, SS = X0 if False else W + 10, H - 120, 3.1
g.text((P(HX[0], HZ[0])[0], H + 70 - 34), 'interior 120 x 110 studs (13,200 sq; today 44 x 80 = 3,520), 38 high; ground lawn y +1, gallery lawn y +13.  North = world +z.', fill=SOFT, font=F(12))
# the legend
X0 = W + 10; y = 80
g.text((X0, y), 'NINE HOLES, ONE IDEA EACH, HARDER AS YOU GO', fill=INK, font=F(17, True)); y += 34
for h in D['holes']:
    g.ellipse([X0, y, X0 + 26, y + 26], fill=(250, 250, 250), outline=INK, width=2)
    t = str(h['n']); g.text((X0 + (9 if len(t) == 1 else 5), y + 1), t, fill=INK, font=F(15, True))
    g.text((X0 + 36, y - 1), '%s   par %d' % (h['idea'], h['par']), fill=INK, font=F(16, True))
    words, line, yy = h['line'].split(), '', y + 22
    for wd in words:
        if len(line + ' ' + wd) > 58: g.text((X0 + 36, yy), line, fill=SOFT, font=F(13)); yy += 17; line = wd
        else: line = (line + ' ' + wd).strip()
    g.text((X0 + 36, yy), line, fill=SOFT, font=F(13)); y = yy + 28
tot = sum(h['par'] for h in D['holes'])
g.text((X0, y + 4), 'PAR %d' % tot, fill=INK, font=F(18, True)); y += 40
for s in ['White dashes: one good shot on each hole.',
          'Out of bounds or water: back to the last spot, +1 stroke.',
          'Every hazard pushes the whole dummy on the server, on a fixed',
          '  rhythm (bars, gates) or a steady force (vents, belts, sand).',
          'Up to 4 golfers take turns; scorecard after each hole;',
          '  best 9-hole rounds on the clubhouse leaderboard.',
          'Moving parts run only during a round. Signs: hole number',
          '  and par only.',
          'Sightlines: borders are low rails and bumpers; tall things',
          '  stand at the walls or are glass. The camera keeps the',
          '  dummy and the cup in view and fades what is in between.']:
    g.text((X0, y), s, fill=SOFT, font=F(13)); y += 18
# the side view along hole 7 (z = 23): ground lane, vents lift, the gallery green; hole 8's gap and the water under it
gx, gy, k = M, H + 70 + 40, 5.2
g.text((gx, gy - 10), 'SIDE VIEW along hole 7 (looking north): the vents lift the dummy 12 up onto the gallery green', fill=INK, font=F(14, True))
def SV(x, y): return (gx + (x + 4) * k, gy + 120 - y * k)
g.rectangle([SV(-4, 0), SV(62, -2)], fill=(170, 166, 158))                 # the floor
g.rectangle([SV(-2, 1), SV(24, 0)], fill=LAWN)                              # the ground lane
g.rectangle([SV(24, 0.4), SV(34, 0)], fill=ACC['vent'])                     # the vents
for xx in range(25, 34, 2): arrow(SV(xx, 1.5), SV(xx, 10.5), ACC['vent'], 2, 5)
g.rectangle([SV(34, 12), SV(60, 0)], fill=(200, 194, 184), outline=INK)      # the gallery
g.rectangle([SV(34, 13), SV(50, 12)], fill=LAWN2)
c = SV(46, 13); g.line([c, (c[0], c[1] - 18)], fill=INK, width=2); g.polygon([(c[0], c[1] - 18), (c[0] + 10, c[1] - 14), (c[0], c[1] - 10)], fill=(255, 196, 61))
t = SV(2, 1); g.ellipse([t[0] - 6, t[1] - 12, t[0] + 6, t[1]], fill=(250, 250, 250), outline=INK)
dashed([SV(2, 2), SV(20, 2.5), SV(29, 8), SV(34, 15), SV(44, 13.5)], INK + (160,), 2)
g.text(SV(36, 22), '+12', fill=INK, font=F(12, True))
img.save(sys.argv[1] if len(sys.argv) > 1 else 'golf_plan.png', quality=92)
print('saved', img.size)
