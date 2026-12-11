# THE TV REMOTE MIX (key 'remote'). Owner, 11 Dec 2026: "Do the joke guns in the mix look too" (main: wave 2, the gag
# launchers, each a believable object in the base guns' recipe). A chunky modern TV remote:
#   - a satin charcoal body lofted from rounded sections: a flat top, the underside swelling into the battery bulge the
#     fingers close round at the back (a battery door seam and thumb notch under it), the back end rounded off;
#   - a gloss face panel a step lighter than the body, 1 mm proud, the keys standing on it in groups with clear gaps:
#     the big red power key and a source key at the nose, the D-pad ring with its OK key and two keys behind it, a clear
#     stretch of panel (the hat's seat), the volume and channel rockers with a mute key between, then the 3 x 4 number
#     pad under the thumb. Blank keys: no text or symbols anywhere;
#   - the nose: the smoked IR window carrying the body's own outline round the front, the emitter (node `ir`, the
#     live pivot) a small dark dome behind it at the muzzle.
# Colours, two tones and one accent: satin charcoal bottom shell, a lighter charcoal top shell (8 mm deep, a seam groove
# between them) and gloss face, light grey keys, red only on the power key (its slot is 'red': the kit's 'accent' slot is reserved). Same key, spots, pivot and hat seat as the live model;
# the live side grips (node `grip`) are left off (the judges read them as slots).
# Wrap zones: A (normal) = the body and panel; B (reverse) = the keys; N = the window and lens.
#   blender -b --factory-startup -P tools/roblox/gun_remote.py -- <out_dir>
import bpy, bmesh, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gunkit import P as _P
from gun_solid import live_spots
from gun_m4test import hs, lathe         # (the M4's helpers; importing it sets the phone knobs)

TOP = 0.0135                             # the body's flat top
PT = TOP + 0.001                         # the face panel's top (the keys stand on it)


def rr(u0, u1, v0, v1, r, n=8):
    """a rounded rectangle with true round corners (n segments each), counter-clockwise"""
    pts = []
    for cu, cv, a0 in ((u1 - r, v0 + r, -90), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cu + r * math.cos(a), cv + r * math.sin(a)))
    return pts


def rsec(hw, y0, y1, rt, rb, n=6):
    """a section across the body: hw half wide from y0 to y1, its top corners rt round, its bottom ones rb"""
    pts = []
    for cx, cy, r, a0 in ((hw - rb, y0 + rb, rb, -90), (hw - rt, y1 - rt, rt, 0), (-hw + rt, y1 - rt, rt, 90), (-hw + rb, y0 + rb, rb, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def ring_pts(cz, cx, r, n):
    """an exact circle in (z, x)"""
    return [(cz + r * math.cos(2 * math.pi * i / n), cx + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def prism(pts, y0, y1):
    """an outline in (z, x) pushed straight up from y0 to y1, its exact points kept (slab() runs every outline through the
       curve simplifier, which turns a 5 mm key into a hexagon); the caps are fans round the middle"""
    bm = bmesh.new()
    m = len(pts)
    A = [bm.verts.new(_P(x, y0, z)) for z, x in pts]
    B = [bm.verts.new(_P(x, y1, z)) for z, x in pts]
    for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    for L, y in ((A, y0), (B, y1)):
        c = bm.verts.new(_P(sum(p[1] for p in pts) / m, y, sum(p[0] for p in pts) / m))
        for i in range(m): bm.faces.new((c, L[i], L[(i + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def at_z(pts, zs):
    """the outline (z, x) with a point added wherever an edge crosses one of zs (the loft's rings: a cut whose wall
       crosses a ring between two of its own points comes out a concave n-gon, which the export triangulates across)"""
    out = []
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        out.append(a)
        lo, hi = sorted((a[0], b[0]))
        mids = sorted((z for z in zs if lo + 1e-6 < z < hi - 1e-6), reverse=b[0] < a[0])
        for z in mids:
            t = (z - a[0]) / (b[0] - a[0])
            out.append((z, a[1] + (b[1] - a[1]) * t))
    return out


def groove(outer, inner, top, y_bot):
    """a closed ring cutter between two outlines in (z, x) with the same count, from y_bot up to top(z) (it follows a
       curved underside, so the seam it cuts has one depth all along)"""
    bm = bmesh.new()
    m = len(outer)
    ob = [bm.verts.new(_P(x, y_bot, z)) for z, x in outer]
    ot = [bm.verts.new(_P(x, top(z), z)) for z, x in outer]
    ib = [bm.verts.new(_P(x, y_bot, z)) for z, x in inner]
    it = [bm.verts.new(_P(x, top(z), z)) for z, x in inner]
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bm.faces.new((ib[j], ib[i], it[i], it[j]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        bm.faces.new((ib[i], ib[j], ob[j], ob[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def smooth(bm, deg=50.0):
    K._shade(bm, deg)
    return bm


def loft(rings):
    """rings [(z, [(x, y)...])] (the same count each) -> a closed bm, its ends closed by fans round their middles"""
    bm = bmesh.new()
    loops = [[bm.verts.new(_P(x, y, z)) for x, y in pts] for z, pts in rings]
    m = len(loops[0])
    for A, B in zip(loops, loops[1:]):
        for i in range(m): bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i]))
    for L, (z, pts) in ((loops[0], rings[0]), (loops[-1], rings[-1])):
        cx, cy = sum(p[0] for p in pts) / m, sum(p[1] for p in pts) / m
        c = bm.verts.new(_P(cx, cy, z))
        for i in range(m): bm.faces.new((c, L[i], L[(i + 1) % m]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def remote():
    key = 'remote'
    g = K.SolidGun('w_' + key)
    g.slot('body', '25282c', 'p'); g.rough['body'] = 0.6              # (satin charcoal: no hot edge line)
    g.slot('plate', '3a3e45', 'p'); g.rough['plate'] = 0.25           # (the face panel: a gloss a step lighter)
    g.slot('key', 'b4b8be', 'r')                                       # (light grey rubber keys)
    g.slot('red', 'b0352c', 'p'); g.rough['red'] = 0.5                # (the power key)
    g.slot('window', '2a1418', 'p'); g.rough['window'] = 0.1          # (the smoked IR window)
    g.slot('lens', '4a1622', 'p'); g.rough['lens'] = 0.08             # (the emitter behind it: a deep red glint)
    g.slot('shell', '3a3e45', 'p'); g.rough['shell'] = 0.55           # (the top shell, the face's lighter charcoal, satin)
    g.spots = live_spots(key)
    g.origins['ir'] = (0.0, 0.0, -0.2174)                              # (the live pivot)

    # ---------------------------------------------------------------- THE BODY (node body)
    ST = [(-0.2, 0.0298, -0.0125, TOP - 0.001), (-0.19, 0.0304, -0.0134, TOP), (-0.15, 0.0308, -0.0142, TOP),
          (-0.1, 0.0308, -0.015, TOP), (-0.06, 0.0305, -0.0162, TOP), (-0.03, 0.0302, -0.0178, TOP), (-0.01, 0.0302, -0.0202, TOP),
          (0.018, 0.0308, -0.0238, TOP), (0.038, 0.031, -0.025, TOP), (0.05, 0.0306, -0.0244, TOP - 0.0004),
          (0.058, 0.029, -0.0222, TOP - 0.0014), (0.0628, 0.0255, -0.0188, TOP - 0.0034), (0.065, 0.0205, -0.014, TOP - 0.0063)]
    rings = [(z, rsec(hw, y0, y1, min(0.005, (y1 - y0) / 2 - 1e-4), min(0.01, (y1 - y0) / 2 - 1e-4))) for z, hw, y0, y1 in ST]
    zs_, y0s = [r[0] for r in ST], [r[2] for r in ST]

    def under(z):                                              # (the flat underside's height at z: the loft is straight between rings)
        for (za, ya), (zb, yb) in zip(zip(zs_, y0s), zip(zs_[1:], y0s[1:])):
            if za <= z <= zb: return ya + (yb - ya) * (z - za) / (zb - za)
        return y0s[-1]
    # (the battery door under the back: a seam 0.8 mm deep that follows the curved underside, a thumb notch at its back)
    door = groove(at_z(rr(-0.036, 0.048, -0.0185, 0.0185, 0.0065, n=6), zs_), at_z(rr(-0.0353, 0.0473, -0.0178, 0.0178, 0.0058, n=6), zs_),
                  lambda z: under(z) + 0.0008, -0.045)
    latch = prism(rr(0.035, 0.0425, -0.0065, 0.0065, 0.0028, n=4), -0.045, under(0.0425) + 0.0009)
    # (two shells: the top one in the face's lighter charcoal, 8 mm deep, so the sides show it; a 0.8 mm seam groove
    # between them, 0.5 mm deep, cut by a band whose middle is the body's sections taken 0.5 mm in)
    YS = TOP - 0.008                                           # (8 mm: the seam crosses the rounded back end cleanly)
    inset = [(z, rsec(hw - 0.0005, y0 + 0.0005, y1 - 0.0005, min(0.0045, (y1 - y0) / 2 - 6e-4), min(0.0095, (y1 - y0) / 2 - 6e-4)))
             for z, hw, y0, y1 in ST]
    inset[0] = (inset[0][0] + 0.0005, inset[0][1]); inset[-1] = (inset[-1][0] - 0.0005, inset[-1][1])   # (ends off the caps' planes)
    big = rr(-0.25, 0.1, -0.05, 0.05, 0.005, n=2)
    seam = lambda: hs([prism(big, YS - 0.0004, YS + 0.0004)], cuts=[loft(inset)], bevel=0.0, cb=0.0)
    add(g, 'body_wzA__body', hs([loft(rings)], cuts=[prism(big, YS, 0.05), seam(), door, latch], bevel=0.0, cb=0.0003))
    add(g, 'body_wzA__shell', hs([loft(rings)], cuts=[prism(big, -0.05, YS), seam()], bevel=0.0, cb=0.0003))
    # (the face panel, a step lighter, 1 mm proud, 5 mm in from the edges)
    add(g, 'body_wzA__plate', hs([prism(rr(-0.19, 0.0205, -0.025, 0.025, 0.01), TOP - 0.001, PT)], bevel=0.0005))

    # ---------------------------------------------------------------- THE KEYS (node key): fewer, bigger, prouder
    def knob(z, x, r, h, n=24):
        return hs([prism(ring_pts(z, x, r, n), PT - 0.0005, PT + h)], bevel=min(0.0013, h * 0.4), segs=2)

    def pill(z0, z1, x0, x1, r, h, n=4):
        return hs([prism(rr(z0, z1, x0, x1, r, n=n), PT - 0.0005, PT + h)], bevel=min(0.0013, h * 0.4), segs=2)
    add(g, 'key_wzB__red', knob(-0.18, -0.0145, 0.0078, 0.0042, 32))                     # (power)
    add(g, 'key_wzB__key', knob(-0.18, 0.0145, 0.0056, 0.0032))                          # (source)
    DZ = -0.149                                                                           # (the D-pad; 18 mm clear of the hat's seat, as live)
    add(g, 'key_wzB__key', hs([prism(ring_pts(DZ, 0.0, 0.021, 48), PT - 0.0005, PT + 0.0036)],
                              cuts=[prism(ring_pts(DZ, 0.0, 0.0105, 32), PT - 0.002, PT + 0.006)], bevel=0.0012, segs=2, cb=0.0004))
    add(g, 'key_wzB__key', knob(DZ, 0.0, 0.0085, 0.0042, 32))                            # (OK)
    for sx in (-1, 1):
        add(g, 'key_wzB__key', knob(DZ + 0.022, sx * 0.0195, 0.0042, 0.0028, 20))        # (back, menu)
        add(g, 'key_wzB__key', pill(-0.087, -0.045, sx * 0.0165 - 0.0055, sx * 0.0165 + 0.0055, 0.0054, 0.0036, n=6))   # (vol, ch)
    add(g, 'key_wzB__key', knob(-0.066, 0.0, 0.0048, 0.0028, 20))                        # (mute)
    for row in range(4):                                                                  # (the number pad)
        z = -0.031 + 0.0142 * row
        for col in (-1, 0, 1):
            add(g, 'key_wzB__key', pill(z - 0.0052, z + 0.0052, col * 0.0165 - 0.0066, col * 0.0165 + 0.0066, 0.003, 0.0027, n=2))

    # ---------------------------------------------------------------- THE NOSE (window) AND THE EMITTER (node ir)
    # (the smoked window is the body's own nose: the same sections carried on and rounded off, a hair inside where they
    # overlap; the emitter a small dark dome behind it at the muzzle)
    NS = [(-0.1996, 0.0297, -0.0124, 0.0124), (-0.206, 0.0292, -0.0121, 0.0121), (-0.2105, 0.0278, -0.0112, 0.0112),
          (-0.2135, 0.0255, -0.0098, 0.0098), (-0.2148, 0.0222, -0.0078, 0.0078)]
    add(g, 'nose_wzN__window', smooth(loft([(z, rsec(hw, y0, y1, min(0.005, (y1 - y0) / 2 - 1e-4), min(0.01, (y1 - y0) / 2 - 1e-4)))
                                     for z, hw, y0, y1 in NS])))
    add(g, 'ir_wzN__lens', lathe([(-0.2135, 0), (-0.2135, 0.0038), (-0.2156, 0.0038), (-0.2167, 0.0029), (-0.2174, 0.0014), (-0.2174, 0)],
                                 y=0.0, sides=40))
    return g


BUILD = {'remote': remote}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    os.makedirs(out_dir, exist_ok=True)
    for key in argv[1:] or list(BUILD):
        g = BUILD[key]()
        path, lo, hi, tris, n = g.export(out_dir)
        for (node, slot), bm in sorted(g.pieces.items()):
            print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
