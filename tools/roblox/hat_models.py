# The Roblox game's weapon hats (JANKFIRE's "hat" cosmetic: a small hat that sits on your gun), built for Roblox in
# headless Blender on the same kit as the guns (gunkit.py). One function per hat; each returns a gunkit.Gun.
#
#   blender -b --factory-startup -P tools/roblox/hat_models.py -- <out_dir> [id ...]
#
# writes <out_dir>/hats_upload.glb (every hat in one file, turned for Roblox, 10 x size, each piece named
# "<hat>_<node>__<look>"), <out_dir>/hats.json (each hat's bounds) and roblox/src/shared/GunHatData.luau (the book the
# game reads: the hats, their file bounds, the spot on every gun, the moving bits). Preview cards: hat_preview.py.
#
# THE HAT FRAME: the weapon frame (metres, x right, y up, z BACK), the hat's foot on y = 0 round the origin, its front
# toward -z (the muzzle). A hat is about 7 cm across, built at the size it wears on a rifle; the spot on each gun
# scales it.
# THE LOOK (owner's rules: vault Principles/Design principles.md; memories chunky-model-style, less-colourful-look):
# a polished charm, not a joke prop. A few big rounded masses, two or three flat colours, SmoothPlastic, no pictures;
# Neon only for the halo, whose glow is the point. What each hat is comes from the web game (shared/cosmetics.js,
# public/js/skins.js HAT_BUILD); the shapes and colours are our own.
# MOVING BITS (named nodes, run on the client by GunHats.luau): the propeller's `prop` spins, the halo's `halo`
# bobs, the googly eyes' `pupil_l` / `pupil_r` rattle in the eyes' plane, the tricorne's three stars twinkle in turn.
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
from gunkit import Gun, P, lin, hex_rgb

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT = 10.0  # the upload is 10 x the hat's size: one stud in the template = 0.1 m (no tiny MeshParts)

HATS = ['party', 'cone', 'cowboy', 'chef', 'propeller', 'eyes', 'tophat', 'halo', 'crown', 'duck', 'royalduck', 'tricorne',
        'bauble', 'elfhat', 'santa']
# (4 Dec 2026: 'antlers' is built below but not shipped: seven critic rounds at 4-5/10, it doesn't read yet. Santa, elf
# and bauble passed at 8)
NAMES = {'party': 'Party Hat', 'cone': 'Traffic Cone', 'cowboy': 'Cowboy Hat', 'chef': 'Chef Hat',
         'propeller': 'Propeller Cap', 'eyes': 'Googly Eyes', 'tophat': 'Top Hat', 'halo': 'Halo', 'crown': 'Crown',
         'duck': 'Tiny Duck', 'royalduck': 'Royal Duck', 'tricorne': 'Star Tricorne',
         'bauble': 'Bauble', 'elfhat': 'Elf Hat', 'antlers': 'Reindeer Antlers', 'santa': 'Santa Hat'}
RARITY = {'party': 'free', 'cone': 'free', 'cowboy': 'common', 'chef': 'common', 'propeller': 'rare', 'eyes': 'rare',
          'tophat': 'epic', 'halo': 'epic', 'crown': 'legendary', 'duck': 'legendary', 'royalduck': 'legendary',
          'tricorne': 'legendary', 'bauble': 'common', 'elfhat': 'rare', 'antlers': 'epic', 'santa': 'legendary'}
# an event's own (4 Dec 2026, the Christmas event shop, shop-gui): only from that event's container (the Christmas
# Duffel Bag), never the regular bag or the shop's singles. GunHatData marks the hat event = "xmas"; LootTable.eventOf
EVENT = {'bauble': 'xmas', 'elfhat': 'xmas', 'antlers': 'xmas', 'santa': 'xmas'}
# VIP only (the shop session's VIP pack, 16 Nov 2026): in no container and no shop rotation, worn on every gun once
# owned. GunHatData marks the hat vip = true; LootTable.vipOnly reads it. (NOT the Star Tricorne: it is the VIP daily
# reward's, and the VIP pack hands out every vip thing; its daily-only mark is the shop's VipDailyData.EXCLUSIVE)
VIP = {'royalduck'}


# ------------------------------------------------------------------ solids of our own (round things the kit lacks)
def autosmooth(bm, deg=40):
    """every face shades smooth; an edge between faces more than `deg` apart stays a crisp crease"""
    bm.normal_update()
    for f in bm.faces: f.smooth = True
    lim = math.cos(math.radians(deg))
    for e in bm.edges:
        fs = e.link_faces
        e.smooth = len(fs) == 2 and fs[0].normal.dot(fs[1].normal) > lim


def put(g, piece, bm, deg=40):
    """fold a finished solid into a piece, keeping its own smoothing"""
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    autosmooth(bm, deg)
    me = bpy.data.meshes.new('tmp')
    bm.to_mesh(me); bm.free()
    g._bm(piece).from_mesh(me)
    bpy.data.meshes.remove(me)


def V(bm, M, x, y, z):
    return bm.verts.new(P(*(M @ Vector((x, y, z)))))


def T(x=0.0, y=0.0, z=0.0): return Matrix.Translation(Vector((x, y, z)))
def S(x, y=None, z=None): return Matrix.Diagonal(Vector((x, x if y is None else y, x if z is None else z, 1.0)))
def RX(a): return Matrix.Rotation(a, 4, 'X')
def RY(a): return Matrix.Rotation(a, 4, 'Y')
def RZ(a): return Matrix.Rotation(a, 4, 'Z')
I4 = Matrix.Identity(4)


def rounded(pts, radii, seg=4):
    """an open outline [(r, y)] with some corners rounded: radii[i] for point i (0 = keep it sharp)"""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        rad = radii[i] if i < len(radii) else 0
        A, Pp, B = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[i + 1])
        a, b = A - Pp, B - Pp
        la, lb = a.length, b.length
        if rad <= 0 or la < 1e-9 or lb < 1e-9: out.append(pts[i]); continue
        d1, d2 = a / la, b / lb
        th = math.acos(max(-1.0, min(1.0, d1.dot(d2))))
        if th > math.pi - 0.02: out.append(pts[i]); continue
        t = min(rad / math.tan(th / 2), 0.48 * min(la, lb))
        r = t * math.tan(th / 2)
        T1, T2 = Pp + d1 * t, Pp + d2 * t
        C = Pp + (d1 + d2).normalized() * (r / math.sin(th / 2))
        a1 = math.atan2(T1.y - C.y, T1.x - C.x)
        da = (math.atan2(T2.y - C.y, T2.x - C.x) - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(seg + 1):
            ang = a1 + da * k / seg
            out.append((C.x + r * math.cos(ang), C.y + r * math.sin(ang)))
    out.append(pts[-1])
    return out


def arc(cx, cy, rx, ry, a0, a1, n):
    """points on an ellipse from angle a0 to a1 (degrees), n steps"""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def lathe(g, piece, prof, sides=24, M=I4, rfun=None, yfun=None, deg=40):
    """turn a side outline [(r, y)] (bottom to top) round the hat's up axis. an end with r == 0 closes on the axis,
       any other end gets a flat cap. rfun(theta) scales the radius (an oval, pleats); yfun(theta, r, y) lifts a point
       (a curl, a crease). theta 0 = the front (-z), 90 = the right (+x). M (hat frame) is applied last"""
    bm = bmesh.new()
    rings = []
    for (r, y) in prof:
        if r < 1e-7:
            rings.append([V(bm, M, 0.0, y + (yfun(0.0, 0.0, y) if yfun else 0.0), 0.0)])
            continue
        ring = []
        for i in range(sides):
            th = 2 * math.pi * i / sides
            k = rfun(th) if rfun else 1.0
            ring.append(V(bm, M, r * k * math.sin(th), y + (yfun(th, r, y) if yfun else 0.0), -r * k * math.cos(th)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1: continue
        for i in range(sides):
            j = (i + 1) % sides
            if len(a) == 1: bm.faces.new([a[0], b[j], b[i]])
            elif len(b) == 1: bm.faces.new([a[i], a[j], b[0]])
            else: bm.faces.new([a[i], a[j], b[j], b[i]])
    if len(rings[0]) > 1: bm.faces.new(rings[0])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1][::-1])
    put(g, piece, bm, deg)


def sweep(g, piece, sec, sides=32, M=I4, rfun=None, yfun=None, deg=40):
    """a closed cross-section [(r, y)] carried all the way round the up axis: brims, bands, rings"""
    bm = bmesh.new()
    loops = []
    for i in range(sides):
        th = 2 * math.pi * i / sides
        k = rfun(th) if rfun else 1.0
        loops.append([V(bm, M, r * k * math.sin(th), y + (yfun(th, r, y) if yfun else 0.0), -r * k * math.cos(th)) for r, y in sec])
    n = len(sec)
    for i in range(sides):
        A, B = loops[i], loops[(i + 1) % sides]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new([A[j], A[k], B[k], B[j]])
    put(g, piece, bm, deg)


def torus(g, piece, R, r, M=I4, sides=40, minor=14):
    sweep(g, piece, [(R + r * math.cos(2 * math.pi * k / minor), r * math.sin(2 * math.pi * k / minor)) for k in range(minor)], sides, M)


def blob(g, piece, c, rad, M=I4, sides=None, rings=None):
    """an ellipsoid: centre c, radii (rx, ry, rz) in its own frame, then M (about its centre)"""
    big = max(rad)
    sides = sides or (12 if big < 0.006 else 20)
    rings = rings or (7 if big < 0.006 else 12)
    prof = [(math.sin(math.pi * k / rings), -math.cos(math.pi * k / rings)) for k in range(rings + 1)]
    prof[0], prof[-1] = (0.0, -1.0), (0.0, 1.0)
    lathe(g, piece, prof, sides, T(*c) @ M @ S(*rad), deg=60)


def slab(g, piece, outline, t, M=I4, bev=0.0012, seg=2):
    """a flat outline [(u, v)] in the hat's x-y plane, `t` thick along z, chamfered round, then M"""
    bm = bmesh.new()
    F = [V(bm, M, u, v, -t / 2) for u, v in outline]
    B = [V(bm, M, u, v, t / 2) for u, v in outline]
    n = len(outline)
    bm.faces.new(F); bm.faces.new(B[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([F[i], F[j], B[j], B[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bev > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, offset_type='OFFSET', segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    put(g, piece, bm, 50)


def stadium2d(u0, u1, r, n=6):
    """a flat stadium (a long rounded blade) from u0 to u1 along u, 2r wide, centred on v = 0"""
    pts = [(u1 + r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in [-90 + 180 * k / n for k in range(n + 1)]]
    pts += [(u0 + r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in [90 + 180 * k / n for k in range(n + 1)]]
    return pts


def duckbill(g, piece, seam, yc, zb, zt, hw, top, low, up, gap=0.0013, M=I4, n=24, p=2.6):
    """a rubber duck's bill (16 Nov, the owner on the Ducky guns' rods: "looks nothing like a beak"): a wide flat
       spatula from its root zb (sunk in the head) to its round tip zt (zt < zb: forward), hw half wide (a little wider
       toward the tip), the upper half `top` thick over the mouth line yc, the lower half `low` thick under it, a bit
       narrower and shorter, the tip turned `up` higher. Between the halves a dark seam (the `seam` piece) sunk 1.5 mm
       in, so the mouth line reads from the side and the front. M (hat frame) is applied last"""
    def loft(pc, us, w_k, y_off, t_up, t_dn, u_end):
        bm = bmesh.new()
        rings = []
        for u in us:
            uu = u * u_end
            w = hw * w_k * (0.92 + 0.12 * uu) * (math.sqrt(max(0.0, 1 - ((u - 0.5) / 0.5) ** 2)) if u > 0.5 else 1.0)
            thin = (1 - 0.2 * uu) * (1 - 0.3 * max(0.0, (u - 0.5) / 0.5) ** 2)
            w = max(w, hw * 0.05)
            z = zb + (zt - zb) * uu
            y = yc + y_off + up * uu * uu
            ring = []
            for j in range(n):
                a = 2 * math.pi * (j + 0.5) / n
                c, s = math.cos(a), math.sin(a)
                ex = math.copysign(abs(c) ** (2 / p), c)
                ey = math.copysign(abs(s) ** (2 / p), s)
                ring.append(V(bm, M, w * ex, y + (t_up if s > 0 else t_dn) * thin * ey, z))
            rings.append((ring, y + (t_up - t_dn) * thin * 0.5, z))
        for (a, _, _), (b, _, _) in zip(rings, rings[1:]):
            for j in range(n):
                k = (j + 1) % n
                bm.faces.new([a[j], a[k], b[k], b[j]])
        for idx, flip in ((0, True), (-1, False)):
            ring, y, z = rings[idx]
            c = V(bm, M, 0.0, y, z)
            for j in range(n):
                k = (j + 1) % n
                bm.faces.new([ring[k], ring[j], c] if flip else [ring[j], ring[k], c])
        put(g, pc, bm, 55)
    us = (0.0, 0.15, 0.3, 0.45, 0.58, 0.7, 0.8, 0.88, 0.94, 0.98, 1.0)
    loft(piece, us, 1.0, 0.0, top, 0.0004, 1.0)                    # the upper bill, flat underneath
    loft(piece, us, 0.9, -gap, 0.0003, low, 0.93)                  # the lower bill: narrower, its tip behind
    loft(seam, us, 0.84, -gap * 0.5, 0.0006, 0.0006, 0.9)         # the mouth line, sunk in between


# ------------------------------------------------------------------ the hats
BUILD = {}


def hat(fn):
    BUILD[fn.__name__] = fn
    return fn


# ROUND 4 (the first judging, 5/10: "loud primaries, no shared look, uneven sizes, the eyes and halo read as toy-jank"):
# one calm palette, one shared trim, the crown / duck / eyes up to the others' weight, the eyes and the halo rebuilt.
# ROUND 5 (the second judging, 6/10 in game: "the gold reads as bright yellow plastic, a different value on every hat;
# no common mount; halo a flat yellow sticker; crown points like cat ears; eyes' tray and rims are noise"): every colour
# a step darker and greyer than it should look (the hall's lamps lift warm colours and saturate them), ONE brass
# (darker), every hat on the same small slate foot with a brass rim (the set's mount: nothing sits bare, floats or
# sinks), the halo a solid pale-gold ring with a soft glow shell, the crown's points twice as tall with ball tips and
# one stone front and back, the eyes plain white with slate pupils on a slate plate, sizes evened.
# ROUND 6 (the third judging, 6.5/10: "the halo a donut on a cake pick, the eyes a gag sticker, the palette louder in
# game than in Blender"): the halo floats again (no stem), thinner, with a glow that shows; the googly eyes are set into
# a felt cap (a hat, not a sticker); party sage, cone terracotta on the shared round foot, duck ochre with real eyes,
# the crown's velvet deeper.
# ROUND 7 (the fourth judging, 7/10: "the palette fix shows in Blender, not in game; the halo an onion ring over an
# empty foot; the crown the loudest and widest piece; the propeller cap a desk bell"): colours tuned against the in-game
# shots (cone, cap and duck a fifth less saturated, the crown in a darker brass and a deeper wine, smaller), the halo a
# wide thin Neon ring just over its foot, a real peak on the cap, the party hat's foot roll thinner.
# ROUND 8 (the fifth judging, 7.3/10: "from other players' view the halo is a solid pale disc, the eyes show only
# their backs"): the halo thinner with a bigger opening, tipped further, a dimmer Neon; the eyes splayed out to the
# sides and tipped less far back, so they read from the side and the front too.
GOLD = '8f7849'    # the set's one brass (in the hall it reads as a warm brass, not yellow)
WINE = '4c2029'    # the deep accent (round 6: a step deeper; it read as bright red on the crown)
CREAM = 'c9c1b0'   # warm off-white
SLATE = '3c4048'   # the foot every hat stands on
FOOT_H = 0.0045    # the foot's height: every hat stands this much higher than it is built
# each hat's size against how it is built (applied round the foot), a turn round its up axis, its foot
SIZE = {'crown': 1.3, 'duck': 1.12, 'halo': 1.0, 'cone': 1.05, 'chef': 0.95, 'royalduck': 1.05, 'tricorne': 0.85}
TURN = {'duck': 35, 'antlers': 40}  # (the antlers turned so the two stay apart from the eye and from the side)  # degrees, the face toward the gun's left: the side the player sees in first person
# (round 13: not the googly eyes, which stand on the gun themselves)
FOOT = {'party': 0.031, 'cowboy': 0.0255, 'chef': 0.0275, 'propeller': 0.0325, 'tophat': 0.025, 'halo': 0.016,
        'crown': 0.0315, 'duck': 0.026, 'cone': 0.029, 'royalduck': 0.0235, 'tricorne': 0.0235,
        'bauble': 0.0245, 'elfhat': 0.0255, 'antlers': 0.0245, 'santa': 0.0315}


@hat
def party():
    """PARTY HAT: a tall cone in a sage green, a brass roll at its foot, a cream ring round its middle and a cream
       pom-pom on the tip"""
    g = Gun('hat_party')
    g.slot('cone', '667b6c'); g.slot('trim', CREAM); g.slot('gold', GOLD)  # (round 6: sage, in the set's family)
    H, R = 0.084, 0.0285
    lathe(g, 'cone__cone', rounded([(0, 0), (R, 0), (0.0034, H), (0, H)], [0, 0.003, 0.002]), 28)
    torus(g, 'band__gold', R - 0.0006, 0.003, T(0, 0.003, 0))
    y = 0.042
    torus(g, 'ring__trim', R + (0.0034 - R) * y / H + 0.0004, 0.0024, T(0, y, 0))
    blob(g, 'pom__trim', (0, H + 0.006, 0), (0.0108, 0.0102, 0.0108))
    return g


@hat
def cone():
    """TRAFFIC CONE: a terracotta cone with two cream collars, on the set's slate foot"""
    g = Gun('hat_cone')
    g.slot('cone', '7f5546'); g.slot('band', 'c2baa9')  # (round 6: terracotta, on the set's round foot)
    y0, y1, r0, r1 = 0.0, 0.082, 0.0262, 0.0078
    def rc(y): return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    lathe(g, 'cone__cone', rounded([(0, y0), (r0, y0), (r1, y1), (0, y1)], [0, 0, 0.0025]), 28)
    for a, b in ((0.028, 0.040), (0.051, 0.060)):
        lathe(g, 'band__band', [(rc(a) + 0.0009, a), (rc(b) + 0.0009, b)], 28)
    return g


@hat
def cowboy():
    """COWBOY HAT: a felt hat, the brim rolled up at the sides, a creased crown, a dark band with a brass buckle on the
       side the player sees"""
    g = Gun('hat_cowboy')
    g.slot('felt', '6a4d38'); g.slot('band', '35302b'); g.slot('gold', GOLD)
    ri, ro, t = 0.017, 0.052, 0.0046
    sec = [(ri, 0.0), (ro - t / 2, 0.0)] + arc(ro - t / 2, t / 2, t / 2, t / 2, -90, 90, 6)[1:-1] + [(ro - t / 2, t), (ri, t)]
    def curl(th, r, y):
        u = max(0.0, (r - 0.03) / (ro - 0.03))
        # (the front and back droop a little: round 9 halved it again, the brim's ends dipped into the gun's top)
        return 0.016 * u * u * abs(math.sin(th)) ** 1.6 - 0.0012 * u * u * math.cos(th) ** 2
    oval = lambda th: 1 + 0.13 * math.cos(th) ** 2
    sweep(g, 'brim__felt', sec, 48, rfun=oval, yfun=curl)
    crown_oval = lambda th: 1 + 0.16 * math.cos(th) ** 2
    def crease(th, r, y):
        w = max(0.0, min(1.0, (y - 0.03) / 0.014))
        x = r * crown_oval(th) * math.sin(th)
        return -0.0085 * w * math.exp(-(x / 0.0085) ** 2)
    prof = rounded([(0, 0.002), (0.0235, 0.002), (0.0228, 0.03), (0.019, 0.044), (0, 0.046)], [0, 0, 0.004, 0.004])
    lathe(g, 'crown__felt', prof, 32, rfun=crown_oval, yfun=crease)
    lathe(g, 'band__band', [(0.0244, 0.003), (0.0241, 0.0115)], 32, rfun=crown_oval)
    g.box('buckle__gold', (-0.0268, -0.0236), (0.0028, 0.0118), (-0.0058, 0.0058), bev=0.0016)
    return g


@hat
def chef():
    """CHEF HAT: a band and a soft pleated puff over it, warm off-white, a thin brass line round the band"""
    g = Gun('hat_chef')
    g.slot('puff', 'c8c0b1'); g.slot('band', 'b4ac9c'); g.slot('gold', GOLD)
    lathe(g, 'band__band', rounded([(0, 0), (0.0245, 0), (0.0255, 0.022), (0, 0.022)], [0, 0.0025, 0]), 32)
    prof = [(0, 0.017), (0.024, 0.019)] + arc(0.012, 0.04, 0.024, 0.022, -60, 90, 10)[1:]
    prof[-1] = (0, prof[-1][1])
    pleat = lambda th: 1 + 0.055 * math.cos(6 * th)  # (round 5: shallower pleats: it read as a cauliflower)
    lathe(g, 'puff__puff', [p for p in prof if p[0] >= 0], 48, rfun=pleat)
    torus(g, 'line__gold', 0.0252, 0.0016, T(0, 0.0045, 0))
    return g


@hat
def propeller():
    """PROPELLER CAP: a slate-blue cap with a darker band round its foot and a short visor, a brass post and hub, two
       wide cream blades (they spin)"""
    g = Gun('hat_propeller')
    g.slot('cap', '4f5868'); g.slot('visor', '3c4350'); g.slot('gold', GOLD); g.slot('blade', CREAM)
    R, Hc = 0.031, 0.027
    lathe(g, 'cap__cap', [(0, 0), (R, 0)] + arc(0, 0, R, Hc, 0, 90, 10)[1:], 32)
    lathe(g, 'cap__visor', [(R + 0.0006, 0.0), (R + 0.0006, 0.0065), (R - 0.0012, 0.0075)], 32)  # (round 5: a band)
    inner = [(0.0292 * math.sin(math.radians(a)), -0.0292 * math.cos(math.radians(a))) for a in range(-72, 73, 12)]
    outer = [(0.031 * math.sin(math.radians(a)), -0.058 * math.cos(math.radians(a))) for a in range(72, -73, -12)]
    g.yprism('visor__visor', inner + outer, 0.0, 0.0058, bev=0.0028)  # (round 7: a longer, thicker peak: it read as a bell)
    g.cyl('post__gold', 0.0036, (0, Hc - 0.002, 0), (0, Hc + 0.0125, 0), sides=12, bev=0.0012)
    yp = Hc + 0.0135
    g.cyl('prop__gold', 0.0078, (0, yp - 0.0036, 0), (0, yp + 0.0036, 0), sides=16, bev=0.0018)
    for s in (1, -1):
        slab(g, 'prop__blade', stadium2d(0.0055, 0.037, 0.0125), 0.0074, T(0, yp, 0) @ RY(0 if s > 0 else math.pi) @ RX(math.radians(90 + 7)), bev=0.0024)
    return g


# THE GOOGLY EYES, round 13 (17 Nov 2026, the owner: "googly eyes should just be placed on the gun like in
# JANKFIRE!"): the web game's eyes (public/js/skins.js eyes(): two white balls sph(0.3) at x = +-0.32, a black ball
# sph(0.14) pushed 0.24 forward on each, the pupils rattling), straight on the gun's top. No foot, no cap, no saddle:
# the two balls stand on the gun themselves (SEATED), looking forward along the barrel. One web hat unit is about
# 6.2 cm here (the web chef's band r 0.4 = ours 2.45 cm), which gives the size the old eyes already had.
# They sit at their own height on every seat (eyes_rest: the pair dropped straight down onto the gun's top until a
# ball touches, then EYE_SINK in), so on a rail or a round scope they straddle it; hat_spots.py writes that height
# into each spot (ey, and ey3 at the third-person size), and GunHats places the eyes there.
# (rounds 4 to 8 had them on a slate plate, then set into a felt cap looking up and back at the player)
EYE_R = 0.0186     # the white balls' radius
EYE_X = 0.0198     # their centres, either side of the seat
PUPIL_R = 0.0087   # the black balls'
PUPIL_Z = 0.0149   # how far forward of each white ball's centre (toward the muzzle) its pupil's centre is
EYE_SINK = 0.001   # how far the balls go into the gun where they touch (x their size): a contact patch, no gap
THIRD = 1.5        # GunHats.THIRD: the third-person size, which rests at its own height on a round top
EYE_INSET = 0.028  # on a seat off a katana's pommel end (pitch 90) the eyes sit on the handle's top this far in
# (18 Nov 2026, the owner: "googly eyes need to be larger too"): the eyes are drawn EYES_GROW times the seat's size on
# every gun. The model and its upload stay as they are; GunHats scales them (GunHatData's SIZE, written by hat_spots.py),
# eyes_seat finds their rest height at that size and hat_clip.py checks them at it
EYES_GROW = 1.4
SIZE = {'eyes': EYES_GROW}


@hat
def eyes():
    """GOOGLY EYES: two white balls side by side straight on the gun, a black pupil ball pushed forward on each,
       looking along the barrel (the web game's eyes); the pupils rattle"""
    g = Gun('hat_eyes')
    g.slot('eye', 'd6d3cb'); g.slot('pupil', '2a2c33')
    for s_, node in ((-1, 'pupil_l'), (1, 'pupil_r')):
        x = s_ * EYE_X
        blob(g, 'eye__eye', (x, EYE_R, 0.0), (EYE_R, EYE_R, EYE_R), sides=36, rings=20)
        blob(g, node + '__pupil', (x, EYE_R, -PUPIL_Z), (PUPIL_R, PUPIL_R, PUPIL_R), sides=24, rings=14)
    return g


def eyes_balls(S=1.0):
    """the eyes' balls at size S, hat frame: [(x, y, z, r)] (the white ones and the pupils)"""
    out = []
    for s_ in (-1, 1):
        out.append((s_ * EYE_X * S, EYE_R * S, 0.0, EYE_R * S))
        out.append((s_ * EYE_X * S, EYE_R * S, -PUPIL_Z * S, PUPIL_R * S))
    return out


def eyes_rest(top, x, z, yaw=0.0, S=1.0, rings=12, around=24):
    """the googly eyes' foot height on a gun (the y of their hat frame's floor, weapon frame): the pair at size S,
       turned `yaw` degrees round the gun's up axis, centred on (x, z), dropped straight down onto the gun's top until
       a ball touches, then EYE_SINK x S into it. top(x, z) = the highest surface of the gun there, None = nothing.
       Every ball's underside is tried column by column. None when nothing is under the eyes"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    need = None
    for bx, by, bz, r in eyes_balls(S):
        # (round the up axis as GunHats' CFrame.Angles(0, yaw, 0): x' = x cos + z sin, z' = -x sin + z cos)
        cx, cz = x + bx * c + bz * s, z - bx * s + bz * c
        for i in range(rings + 1):
            rho = r * i / rings
            dy = -math.sqrt(max(r * r - rho * rho, 0.0))  # the underside at that distance from the ball's axis
            for j in range(around if i else 1):
                a = 2 * math.pi * j / around
                ys = top(cx + rho * math.cos(a), cz + rho * math.sin(a))
                if ys is None: continue
                y = ys - dy - by  # the floor height at which this column of the ball just touches
                if need is None or y > need: need = y
    return None if need is None else need - EYE_SINK * S


def eyes_seat(top, sp):
    """the eyes' own seat on a spot (a hat_spots.json line): (x, ey, ey3, z) = their floor height at the first-person
       size and at the third-person size, and their z (on a katana's pommel seat, pitch 90: upright on the handle's
       top, EYE_INSET in from its end)"""
    x, z = sp.get('x', 0.0), sp['z']
    if sp.get('pitch', 0) == 90: z -= EYE_INSET * EYES_GROW
    if 'ez' in sp: z = sp['ez']  # (a seat may stand its eyes elsewhere along the gun than its hats: hat_spots.json "ez")
    s = sp.get('s', 1.0) * EYES_GROW
    return x, eyes_rest(top, x, z, sp.get('yaw', 0), s), eyes_rest(top, x, z, sp.get('yaw', 0), s * THIRD), z


# the nodes that stand on the gun themselves, with no foot under them: they count as the hat's foot in the clip check
# (hat_clip.py; they are meant to sit EYE_SINK in where they touch)
SEATED = {'eyes': ('eye',)}


@hat
def tophat():
    """TOP HAT: a tall slate crown (lighter than the guns' charcoal) on a brim that lifts a little at the sides, a wine
       band with a brass buckle on the side the player sees"""
    g = Gun('hat_tophat')
    g.slot('felt', '4a5160'); g.slot('band', WINE); g.slot('gold', GOLD)
    ri, ro, t = 0.015, 0.041, 0.0042
    sec = [(ri, 0.0), (ro - t / 2, 0.0)] + arc(ro - t / 2, t / 2, t / 2, t / 2, -90, 90, 6)[1:-1] + [(ro - t / 2, t), (ri, t)]
    def curl(th, r, y):
        u = max(0.0, (r - 0.026) / (ro - 0.026))
        return 0.0065 * u * u * abs(math.sin(th)) ** 2
    oval = lambda th: 1 + 0.1 * math.cos(th) ** 2
    sweep(g, 'brim__felt', sec, 48, rfun=oval, yfun=curl)
    lathe(g, 'crown__felt', rounded([(0, 0.002), (0.0222, 0.002), (0.0242, 0.058), (0, 0.058)], [0, 0, 0.0035]), 32, rfun=lambda th: 1 + 0.08 * math.cos(th) ** 2)
    lathe(g, 'band__band', [(0.0233, 0.0035), (0.0237, 0.0145)], 32, rfun=lambda th: 1 + 0.08 * math.cos(th) ** 2)
    g.box('buckle__gold', (-0.0256, -0.0228), (0.0042, 0.0138), (-0.005, 0.005), bev=0.0015)
    return g


HALO_Y = 0.019
HALO_TILT = 20  # degrees: the ring's face turned a little toward the player behind the gun


@hat
def halo():
    """HALO: a wide thin ring of warm-gold light floating just over its foot (it bobs)"""
    g = Gun('hat_halo')
    # (round 2: pale Neon blew out to white; round 3: darker Neon read lemon; round 4: a flat Neon band read as a flat
    # yellow sticker. round 5: the ring itself is solid SmoothPlastic, round in section and thick, so it shades like the
    # other hats; the glow is a thin see-through Neon shell round it)
    # (round 6: the stem made it a donut on a cake pick: it floats again over its foot, half as thick, and its glow
    # shell is denser so it reads as light)
    # (round 7: it floated far over an empty foot and read as a matte onion ring: a wide, thin ring just over its foot,
    # the ring itself Neon in a muted warm gold, a fifth see-through, so it glows without blowing out)
    g.slot('halo', '8c7b55', 'n', 0.75)  # (round 8: dimmer, thinner, a bigger opening: from the side it closed up)
    M = T(0, HALO_Y, 0) @ RX(math.radians(HALO_TILT))
    torus(g, 'halo__halo', 0.032, 0.0025, M, sides=56, minor=12)
    return g


@hat
def crown():
    """CROWN: a brass band with five tall points, a ball on each tip, a wine velvet dome inside, one stone front and
       back"""
    g = Gun('hat_crown')
    g.slot('gold', '7a6843'); g.slot('velvet', '3d1d24'); g.slot('gem', '57262f')  # (round 7: darker, it was the loudest)
    ri, ro, h = 0.0248, 0.0296, 0.0125
    sec = rounded([(ri, h), (ri, 0), (ro, 0), (ro, h)], [0, 0.0016, 0.0016, 0]) + [(ro - 0.0008, h + 0.0014), (ri + 0.0008, h + 0.0014)]
    sweep(g, 'band__gold', sec, 40)
    lathe(g, 'cap__velvet', [(0, 0.003), (0.0252, 0.003)] + arc(0, 0.003, 0.0252, 0.022, 0, 90, 10)[1:], 32)
    tall = 0.021
    pt = rounded([(0.0085, 0.0), (0.0016, tall), (-0.0016, tall), (-0.0085, 0.0)], [0, 0.0012, 0.0012, 0], 4)
    for i in range(5):
        a = math.radians(36 + 72 * i)  # (no point straight at the player: two frame the back stone)
        M = RY(-a) @ T(0, h - 0.002, -(ri + ro) / 2)
        slab(g, 'points__gold', pt, 0.0044, M, bev=0.0015)
        blob(g, 'points__gold', tuple(M @ Vector((0, tall + 0.0028, 0))), (0.0038, 0.0038, 0.0038))
    for a_deg in (0, 180):
        a = math.radians(a_deg)
        blob(g, 'gems__gem', tuple(RY(-a) @ Vector((0, 0.0064, -ro - 0.0002))), (0.0042, 0.0038, 0.0018), RY(-a))
    return g


@hat
def duck():
    """TINY DUCK: a soft yellow rubber duck riding the gun, turned so the player sees its face"""
    g = Gun('hat_duck')
    g.slot('duck', 'a3926a'); g.slot('beak', '8f6048'); g.slot('eye', '23242a')  # (round 6: ochre)
    g.slot('seam', '4a3024')  # (the bill's mouth line: its own colour, darker)
    blob(g, 'body__duck', (0, 0.0165, 0.003), (0.0225, 0.0175, 0.029))
    blob(g, 'body__duck', (0, 0.0185, -0.014), (0.0185, 0.0165, 0.0165))
    blob(g, 'body__duck', (0, 0.0285, 0.0245), (0.0105, 0.0105, 0.0125), RX(math.radians(-40)))
    for s in (-1, 1):
        blob(g, 'body__duck', (s * 0.0195, 0.0205, 0.006), (0.0055, 0.0105, 0.0165), RZ(s * math.radians(-12)))
    blob(g, 'head__duck', (0, 0.0445, -0.0155), (0.0155, 0.0152, 0.0155))
    duckbill(g, 'beak__beak', 'beak__seam', 0.0412, -0.022, -0.0415, 0.0106, 0.0040, 0.0028, 0.0022)  # (16 Nov: a real bill)
    for s in (-1, 1):
        blob(g, 'eyes__eye', (s * 0.0094, 0.0498, -0.0255), (0.0038, 0.0040, 0.0030))  # (round 6: real eyes)
    return g


ROYAL_GOLD = 'a8894c'  # the Royal Duck's gold: brighter than the set's brass (a polished metal finish in the game)
ROYAL_TURN = 35       # degrees, like the Tiny Duck's TURN


@hat
def royalduck():
    """ROYAL DUCK (VIP): a polished gold duck in a tiny crown, sitting on a wine velvet cushion with gold piping and a
       gold ball at each corner; the Tiny Duck's shape a size smaller, so the two read as one family, this one dressed"""
    g = Gun('hat_royalduck')
    g.slot('gold', ROYAL_GOLD, 'm'); g.slot('velvet', WINE); g.slot('beak', '6e4a30'); g.slot('eye', '23242a'); g.slot('seam', '3a2618')
    # the cushion: a puffy rounded square, its sides along the gun and across it, its corners on the diagonals
    CR, CH = 0.0255, 0.0095
    sq = lambda th: (abs(math.cos(th)) ** 4 + abs(math.sin(th)) ** 4) ** -0.25
    lathe(g, 'cushion__velvet', rounded([(0, 0), (CR, 0), (CR, CH), (0, CH)], [0, 0.0035, 0.0045]), 64, rfun=sq)
    sweep(g, 'piping__gold', [(CR + 0.0002 + 0.0012 * math.cos(2 * math.pi * k / 8), CH * 0.5 + 0.0012 * math.sin(2 * math.pi * k / 8)) for k in range(8)], 64, rfun=sq)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        r = CR * 1.189 - 0.001
        blob(g, 'piping__gold', (r * math.sin(a), CH * 0.5, -r * math.cos(a)), (0.0032, 0.0032, 0.0032))
    # the duck (the Tiny Duck's masses at 0.86), sunk 2 mm into the cushion
    k, y0 = 0.86, CH - 0.002
    def D(c): return (c[0] * k, y0 + c[1] * k, c[2] * k)
    def R(r): return tuple(v * k for v in r)
    blob(g, 'duck__gold', D((0, 0.0165, 0.003)), R((0.0225, 0.0175, 0.029)))
    blob(g, 'duck__gold', D((0, 0.0185, -0.014)), R((0.0185, 0.0165, 0.0165)))
    blob(g, 'duck__gold', D((0, 0.0285, 0.0245)), R((0.0105, 0.0105, 0.0125)), RX(math.radians(-40)))
    for s in (-1, 1):
        blob(g, 'duck__gold', D((s * 0.0195, 0.0205, 0.006)), R((0.0055, 0.0105, 0.0165)), RZ(s * math.radians(-12)))
    hc = D((0, 0.0445, -0.0155))
    hr = 0.0155 * k
    blob(g, 'duck__gold', hc, (hr, 0.0152 * k, hr))
    duckbill(g, 'beak__beak', 'beak__seam', 0.0412, -0.022, -0.0415, 0.0106, 0.0040, 0.0028, 0.0022, M=T(0, y0, 0) @ S(k))
    for s in (-1, 1):
        blob(g, 'eyes__eye', D((s * 0.0094, 0.0498, -0.0255)), R((0.0038, 0.0040, 0.0030)))
    # the tiny crown on its head (narrower than the head): a gold band round its top, five points with ball tips, a
    # velvet dome; tipped a little to one side
    M = T(*hc) @ RZ(math.radians(-8)) @ RX(math.radians(5)) @ T(0, hr * 0.66, 0)
    ri, ro, h = hr * 0.70, hr * 0.70 + 0.0018, 0.0036
    sec = rounded([(ri, h), (ri, 0), (ro, 0), (ro, h)], [0, 0.0006, 0.0006, 0]) + [(ro - 0.0003, h + 0.0006), (ri + 0.0003, h + 0.0006)]
    sweep(g, 'crown__gold', sec, 32, M=M)
    lathe(g, 'dome__velvet', [(0, 0.0008), (ri + 0.0002, 0.0008)] + arc(0, 0.0008, ri + 0.0002, 0.0066, 0, 90, 8)[1:], 24, M=M)
    tall = 0.0056
    pt = rounded([(0.0031, 0.0), (0.0007, tall), (-0.0007, tall), (-0.0031, 0.0)], [0, 0.0005, 0.0005, 0], 3)
    for i in range(5):
        a = math.radians(72 * i)  # (one point straight ahead, over the beak)
        Mp = M @ RY(-a) @ T(0, h - 0.001, -(ri + ro) / 2)
        slab(g, 'crown__gold', pt, 0.0017, Mp, bev=0.0005)
        blob(g, 'crown__gold', tuple(Mp @ Vector((0, tall + 0.001, 0))), (0.0015, 0.0015, 0.0015))
    # the duck and its crown turn on the cushion (the cushion stays square to the gun): its face toward the gun's left,
    # the side the player sees (the Tiny Duck turns whole: TURN)
    for (node, slot), bm in g.pieces.items():
        if node not in ('cushion', 'piping'):
            bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(ROYAL_TURN), 3, 'Z'), verts=bm.verts)
    return g


# THE STAR TRICORNE (17 Nov 2026, round 12): the VIP daily reward's hat, one of the Triangulum trio (the skin-concepts
# session's design: shared notes triangulum-vip-brief.md, sheet triangulum-vip-trio.jpg; its blockout triangulum/
# tri_hat.py is the base of this one). Only Trisangle's daily reward gives it: the shop session's VipDailyData.EXCLUSIVE
# is its daily-only mark (never sold, never in a container, a skin set or the VIP pack), so it is NOT in VIP (the VIP
# pack hands out every vip thing). Worn on every gun once owned (Loot.owns, LootTable.exclusive).
# A navigator's three-cornered hat, made the way a real tricorne is: a round brim folded up along a triangle into three
# walls, so from above it IS the Triangulum mark (three corners, the braid as its lines, a star on each corner). The
# triangle is long at the front like the constellation: the apex forward, the two base corners at the back, the
# brightest star on the back-left (the player's side).
TRI_FELT = '262d4a'     # midnight felt (a step darker and greyer than the gun's 2a355f, as the hats run)
TRI_STAR = 'b9a26c'     # the stars' muted warm-gold light (Neon, a little see-through: pale Neon blows out)
TRI_CORNERS = ((0.0, 'starf', 0.0085), (232.0, 'starl', 0.0095), (128.0, 'starr', 0.0068))  # degrees (0 = front, 90 =
#                                                                                            right), node, star radius
TRI_R = 0.046           # the brim's radius before it is folded up (the corners' reach)
TRI_RI = 0.0165         # the crown's radius
TRI_TW = 0.0034         # the felt's thickness
TRI_LEAN = 0.22         # how far the walls lean out (per unit of height)
TRI_HMIN = 0.0065       # the corners keep a small upright point


def tri_fold(th):
    """the fold line's distance from the centre at angle th (degrees): the triangle's edge there"""
    c = sorted(a for a, _, _ in TRI_CORNERS)
    c = c + [c[0] + 360.0]
    t = th % 360.0
    for a, b in zip(c, c[1:]):
        if a - 1e-9 <= t <= b + 1e-9:
            m, half = (a + b) / 2, (b - a) / 2
            return TRI_R * math.cos(math.radians(half)) / math.cos(math.radians(t - m))
    return TRI_R


def sparkle(r, k=3.4, n=48, ky=1.2):
    """a four-point star's outline (a superellipse pinched to points), a little taller than wide"""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = math.cos(t), math.sin(t)
        out.append((r * math.copysign(abs(x) ** k, x), r * math.copysign(abs(y) ** k, y) * ky))
    return out


@hat
def tricorne():
    """STAR TRICORNE (VIP daily reward): a midnight felt brim folded up into three walls round a low crown, brass braid
       (Metal) along the walls' top edges, a crossed four-point star of light on each corner (they twinkle in turn)"""
    g = Gun('hat_tricorne')
    g.slot('felt', TRI_FELT); g.slot('gold', ROYAL_GOLD, 'm'); g.slot('star', TRI_STAR, 'n', 0.85)
    # the brim and its walls: one closed section swept round, flat from the crown to the fold, then up the wall
    N = 26
    c = sorted(a for a, _, _ in TRI_CORNERS)
    c = c + [c[0] + 360.0]
    ths = []
    for a, b in zip(c, c[1:]):
        ths += [a + (b - a) * k / N for k in range(N)]
    bm = bmesh.new()
    loops, tops = [], []
    for th in ths:
        rf = min(tri_fold(th), TRI_R)
        h = max(TRI_R - rf, TRI_HMIN)
        s, co = math.sin(math.radians(th)), -math.cos(math.radians(th))
        sec = [(TRI_RI, 0.0), (rf + TRI_TW, 0.0), (rf + TRI_TW + TRI_LEAN * h, h), (rf + TRI_LEAN * h, h), (rf, TRI_TW),
               (TRI_RI, TRI_TW)]
        loops.append([V(bm, I4, r * s, y, r * co) for r, y in sec])
        rt = rf + TRI_TW / 2 + TRI_LEAN * h
        tops.append((rt * s, h + 0.0006, rt * co))
    n = len(loops[0])
    for i in range(len(loops)):
        A, B = loops[i], loops[(i + 1) % len(loops)]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new([A[j], A[k], B[k], B[j]])
    put(g, 'brim__felt', bm, 38)
    # the crown: a low rounded dome on the brim
    lathe(g, 'crown__felt', rounded([(0, TRI_TW - 0.001), (TRI_RI + 0.0006, TRI_TW - 0.001), (TRI_RI + 0.0004, 0.022),
                                     (0, 0.0285)], [0, 0, 0.012]), 32)
    # the braid: a brass cord along every wall's top edge
    for p, q in zip(tops, tops[1:] + tops[:1]):
        g.cyl('braid__gold', 0.0017, p, q, sides=6, bev=0.0)
    # a star of light at each corner, two crossed blades so it reads from the side and from above; each its own node
    # (MOVES: they twinkle one after another)
    for th, node, r in TRI_CORNERS:
        s, co = math.sin(math.radians(th)), -math.cos(math.radians(th))
        rr = TRI_R + TRI_TW / 2 + TRI_LEAN * TRI_HMIN + 0.002
        at = T(rr * s, TRI_HMIN + r * 0.75, rr * co)
        for extra in (0.0, 90.0):
            slab(g, '%s__star' % node, sparkle(r), 0.0018, at @ RY(math.pi - math.radians(th) + math.radians(extra)),
                 bev=0.0003)
    return g


# ------------------------------------------------------------------ CHRISTMAS (4 Dec 2026, the event shop)
# four hats for the Christmas Duffel Bag (main: "a Santa-style hat, reindeer antlers, an elf hat, maybe a tiny wreath or
# bauble topper"), in the set's calm palette and on its shared foot: a red a step greyer than it looks, a deep green,
# the set's brass, a warm off-white for fur
XR, XG, XFUR, XBROWN = '81282e', '35583f', 'd6cfc2', '6e5238'  # (the red a step toward the crown's maroon)


def tube(g, piece, spine, radii, sides=20, M=I4, deg=55, cap0=True):
    """a round tube along a bent line (points in the hat frame), its radius at each point; a radius of 0 closes it to a
       point. the rings carry their frame along the line (no twist). M (hat frame) last"""
    bm = bmesh.new()
    pts = [Vector(p) for p in spine]
    n = len(pts)
    tans = []
    for i in range(n):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        tans.append((b - a).normalized())
    ref = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
    u = tans[0].cross(ref).normalized()
    rings = []
    for i in range(n):
        t_ = tans[i]
        u = (u - t_ * u.dot(t_)).normalized()
        v = t_.cross(u).normalized()
        r = radii[i]
        if r < 1e-7:
            rings.append([V(bm, M, *pts[i])])
            continue
        rings.append([V(bm, M, *(pts[i] + (u * math.cos(2 * math.pi * k / sides) + v * math.sin(2 * math.pi * k / sides)) * r)) for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            k2 = (k + 1) % sides
            if len(a) == 1: bm.faces.new([a[0], b[k], b[k2]])
            elif len(b) == 1: bm.faces.new([a[k], a[k2], b[0]])
            else: bm.faces.new([a[k], a[k2], b[k2], b[k]])
    if cap0 and len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    put(g, piece, bm, deg)


def bend(pts, n=16):
    """a smooth line through a few points (Catmull-Rom), n steps between each pair"""
    P_ = [Vector(p) for p in pts]
    P_ = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]
    out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for k in range(n):
            s = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s * s * s))
    out.append(P_[-2])
    return [tuple(v) for v in out]


@hat
def santa():
    """SANTA HAT: a red cap rising from a fur cuff (one fat roll, eight even soft bulges, inside the foot's rim), its top
       folding right over toward the muzzle and the gun's left so the fur pom-pom hangs below the bend"""
    g = Gun('hat_santa')
    g.slot('cap', XR); g.slot('fur', XFUR)
    d = Vector((-0.72, 0, -0.69))
    def at(out, y): return (d.x * out, y, d.z * out)
    line = bend([at(0, 0.006), at(0.001, 0.028), at(0.006, 0.046), at(0.02, 0.056), at(0.032, 0.05), at(0.036, 0.038)], 10)
    n = len(line)
    radii = [0.0235 * (1 - (i / (n - 1)) ** 1.1) + 0.0028 for i in range(n)]
    tube(g, 'cap__cap', line, radii, sides=28)
    r = 0.0078
    sweep(g, 'cuff__fur', [(0.0222 + r * math.cos(2 * math.pi * k / 14), 0.0088 + 1.1 * r * math.sin(2 * math.pi * k / 14)) for k in range(14)], 64,
          rfun=lambda th: 1.0 + 0.04 * math.cos(8 * th) ** 2)
    blob(g, 'pom__fur', tuple(Vector(line[-1]) + Vector((0, -0.004, 0))), (0.0098, 0.0094, 0.0098))
    return g


def bellshape(g, piece, slotp, c, s):
    """a small bell, mouth down at c (its rim), s its height: a domed crown flaring to a lipped skirt, a dark slot round
       its waist and a clapper ball in its mouth"""
    prof = [(0, s), (0.22 * s, s * 0.98), (0.34 * s, s * 0.86), (0.38 * s, s * 0.62), (0.44 * s, s * 0.3), (0.56 * s, s * 0.08),
            (0.6 * s, 0.0), (0.5 * s, 0.0), (0.0, s * 0.15)]
    lathe(g, piece, prof, 24, T(*c))
    torus(g, slotp, 0.4 * s, 0.035 * s, T(c[0], c[1] + 0.48 * s, c[2]), sides=24, minor=6)
    blob(g, slotp, (c[0], c[1] - 0.06 * s, c[2]), (0.18 * s, 0.18 * s, 0.18 * s))


@hat
def elfhat():
    """ELF HAT: a deep-green cone tapering hard, its tip rolling into a one-and-a-half-turn spiral that tapers to a third
       of its thickness, the spiral's plane turned 40 degrees between the gun's left and the muzzle so the player's eye
       and the side both see it; a brass bell hanging free off the spiral's end, clear of the cone; a red cuff of five
       deep points hanging over the rim"""
    g = Gun('hat_elf')
    g.slot('cap', '2c5236'); g.slot('cuff', XR); g.slot('gold', GOLD); g.slot('slot', '2a2620')
    ytop = 0.048
    h = Vector((-math.cos(math.radians(40)), 0.0, -math.sin(math.radians(40))))  # (the spiral's sideways axis)
    up = Vector((0, 1, 0))
    r0 = 0.0165
    top = Vector((0, ytop, 0))
    C = top + h * r0 + up * 0.004
    pts = [(0, 0.008, 0), (0, 0.022, 0), (0, 0.036, 0), tuple(top)]
    N = 26
    for k in range(1, N + 1):
        s = k / N
        th = math.pi - 3 * math.pi * s
        rr = r0 * (1 - 0.62 * s)
        pts.append(tuple(C + h * (rr * math.cos(th)) + up * (rr * math.sin(th))))
    line = bend(pts, 3)
    n = len(line)
    R0 = 0.0186
    k_top = int(n * 0.14)
    def rad(i):
        if i <= k_top:
            return R0 * (1 - 0.68 * i / max(1, k_top))
        s = (i - k_top) / (n - 1 - k_top)
        return R0 * 0.32 * (1 - 0.65 * s)
    tube(g, 'cap__cap', line, [rad(i) for i in range(n)], sides=22)
    blob(g, 'cap__cap', line[-1], (R0 * 0.12, R0 * 0.12, R0 * 0.12))
    def tooth(th):
        f = (th * 5 / (2 * math.pi)) % 1.0
        return 1.0 - abs(f * 2 - 1)
    lathe(g, 'cuff__cuff', [(0.0, 0.006), (0.0215, 0.006), (0.0198, 0.0165), (0.0, 0.0165)], 60,
          yfun=lambda th, r, y: (-0.0068 * tooth(th) if y < 0.007 and r > 0.01 else 0.0))
    tip = Vector(line[-1])
    bc = (tip.x + h.x * 0.004, tip.y - 0.026, tip.z + h.z * 0.004)
    bellshape(g, 'bell__gold', 'bell__slot', bc, 0.0205)
    tube(g, 'bell__gold', [tuple(tip), (bc[0], bc[1] + 0.0205, bc[2])], [0.0015, 0.0015], sides=10)
    return g


@hat
def antlers():
    """REINDEER ANTLERS (the headband people wear): a dark-red arched band, each antler a thick tan beam leaning out 25
       degrees and swept back, one tine forward and two back, every tip tapering to a point; dark brown ears with red
       pads pointing out sideways at each antler's foot; a big red nose on the shooter's side of the arch. The whole
       piece turns 40 degrees on the foot (TURN), so the two antlers stay apart from the eye and from the side"""
    g = Gun('hat_antlers')
    g.slot('horn', 'a8835a'); g.slot('band', '5e1f25'); g.slot('ear', '4e3828'); g.slot('earin', XR); g.slot('nose', XR)
    arc_ = [(0.0215 * math.cos(math.pi * k / 16), 0.0215 * math.sin(math.pi * k / 16) + 0.003, 0.0) for k in range(17)]
    tube(g, 'band__band', arc_, [0.0058] * 17, sides=16)
    for sx in (-1, 1):
        blob(g, 'band__band', (sx * 0.0215, 0.0035, 0), (0.0068, 0.0035, 0.0068))
    blob(g, 'nose__nose', (0, 0.0236, 0.0088), (0.0145, 0.0145, 0.0145))
    sp = math.radians(25)
    for sx in (-1, 1):
        sh = Vector((sx * 0.0152, 0.0183, 0.0))
        outd = Vector((sx * math.sin(sp), math.cos(sp), 0.0))
        back = Vector((0, 0, 1))
        beam = bend([tuple(sh), tuple(sh + outd * 0.016 + back * 0.002), tuple(sh + outd * 0.031 + back * 0.008), tuple(sh + outd * 0.045 + back * 0.017)], 8)
        nb = len(beam)
        tube(g, 'horn__horn', beam, [0.0078 * (1 - 0.8 * (i / (nb - 1)) ** 1.6) for i in range(nb)], sides=16)
        for (s0, d_, r0) in ((0.42, Vector((sx * 0.004, 0.01, -0.017)), 0.0058),
                             (0.6, Vector((sx * 0.007, 0.012, 0.013)), 0.0052),
                             (0.8, Vector((sx * 0.006, 0.009, 0.013)), 0.0046)):
            st = Vector(beam[int(s0 * (nb - 1))])
            e = st + d_
            tine = bend([tuple(st), tuple((st + e) / 2 + Vector((0, 0.002, 0))), tuple(e)], 6)
            nt = len(tine)
            tube(g, 'horn__horn', tine, [r0 * (1 - 0.82 * (i / (nt - 1)) ** 1.4) for i in range(nt)], sides=14)
        M = T(sx * 0.029, 0.012, 0.0) @ RZ(sx * -1.15)
        blob(g, 'ear__ear', (0, 0, 0), (0.0055, 0.0118, 0.0036), M)
        blob(g, 'ear__earin', (0, 0, 0), (0.0036, 0.0082, 0.0018), M @ T(0, 0.0006, 0.0024))
    return g


@hat
def bauble():
    """BAUBLE: a glossy red Christmas ornament with a ring of small cream dots round its middle, a fluted brass cap and
       a fat brass hanging loop, standing in a thin brass collar"""
    g = Gun('hat_bauble')
    g.slot('ball', XR); g.slot('gold', GOLD); g.slot('dots', XFUR)
    R_ = 0.0265
    cy = R_ + 0.0012
    blob(g, 'ball__ball', (0, cy, 0), (R_, R_, R_), sides=36, rings=20)
    torus(g, 'dots__dots', R_ * 0.975, 0.0031, T(0, cy, 0) @ S(1.0, 1.0, 1.0), sides=56, minor=10)  # (barely proud: a painted band)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        blob(g, 'collar__gold', (R_ * 1.035 * math.sin(a), cy, -R_ * 1.035 * math.cos(a)), (0.0026, 0.0026, 0.0026))
    lathe(g, 'collar__gold', rounded([(0.0, 0.0), (0.0098, 0.0), (0.0088, 0.0052), (0.0, 0.0052)], [0, 0.0012, 0.0015, 0]), 32)
    top = cy + R_
    lathe(g, 'cap__gold', rounded([(0, top - 0.005), (0.0122, top - 0.005), (0.0108, top + 0.0058), (0, top + 0.0058)],
                                  [0, 0.0015, 0.002, 0]), 36, rfun=lambda th: 1.0 + 0.07 * math.cos(10 * th))
    torus(g, 'loop__gold', 0.0058, 0.0033, T(0, top + 0.0108, 0) @ RX(math.pi / 2), sides=28, minor=12)
    return g


def foot(g, kind):
    """the set's mount: a thin slate plate with a brass rim under the hat (a disc of radius `kind`, or a pill)"""
    g.slots.setdefault('foot', {'color': SLATE, 'kind': 'p', 'alpha': 1.0})
    g.slots.setdefault('gold', {'color': GOLD, 'kind': 'p', 'alpha': 1.0})
    if kind == 'pill':
        outline = [(x, -z) for x, z in stadium2d(-EYE_X, EYE_X, 0.0165, 8)]
        g.yprism('foot__foot', outline, 0.0, FOOT_H, bev=0.0016)
        rim = [(x, -z) for x, z in stadium2d(-EYE_X, EYE_X, 0.0178, 8)]
        g.yprism('foot__gold', rim, 0.0, 0.0018, bev=0.0006)
    else:
        r = kind
        lathe(g, 'foot__foot', rounded([(0, 0), (r, 0), (r, FOOT_H), (0, FOOT_H)], [0, 0.0012, 0.0014]), 36)
        torus(g, 'foot__gold', r + 0.0002, 0.0012, T(0, 0.0012, 0), sides=40, minor=8)


def make(hid):
    """a hat as the game gets it: built, lifted onto its foot, sized (SIZE) and turned (TURN) round the foot"""
    g = BUILD[hid]()
    f = FOOT.get(hid)
    if f is not None:
        for bm in g.pieces.values():
            bmesh.ops.translate(bm, vec=(0, 0, FOOT_H - 0.0005), verts=bm.verts)  # (Blender z is up)
        foot(g, f)
    s = SIZE.get(hid, 1.0)
    turn = math.radians(TURN.get(hid, 0))
    for bm in g.pieces.values():
        if s != 1.0: bmesh.ops.scale(bm, vec=(s, s, s), verts=bm.verts)
        if turn: bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(turn, 3, 'Z'), verts=bm.verts)
    return g


# ------------------------------------------------------------------ what moves, and how (GunHats.luau reads this)
MOVES = {
    'propeller': {'prop': {'kind': 'spin', 'speed': 9.0}},  # (round 7: calmer: it sits in view the whole time)
    'halo': {'halo': {'kind': 'bob', 'amp': 0.0022, 'speed': 1.2}},
    # the pupils rattle as the web game's do (round 13): a new random jitter every frame, up to 3 mm (the web's 0.05 of
    # a hat unit) sideways (u) and up and down (v), across the front of their eye
    'eyes': {n: {'kind': 'rattle', 'amp': 0.003, 'u': [1.0, 0.0, 0.0], 'v': [0.0, 1.0, 0.0]}
             for n in ('pupil_l', 'pupil_r')},
    # (round 12) the tricorne's three stars twinkle one after another: front, back-left, back-right, then a rest.
    # twinkle = a brightness pulse on the part's Transparency: it rests dim + `dim` above its own and flares to `lift`
    # below it for the first `width` of each turn (speed = turns a second), `phase` later than the turn's start
    'tricorne': {n: {'kind': 'twinkle', 'speed': 0.22, 'phase': ph, 'dim': 0.2, 'lift': 0.1, 'width': 0.25}
                 for n, ph in (('starf', 0.0), ('starl', 0.25), ('starr', 0.5))},
}


# ------------------------------------------------------------------ out
def look(slot):
    """p = SmoothPlastic, n = Neon, m = Metal (the Royal Duck's gold), + two hex digits of opacity when it is
       see-through (HatImport reads it)"""
    code = (slot['kind'] if slot['kind'] in ('n', 'm') else 'p') + slot['color']
    a = slot.get('alpha', 1.0)
    return code + ('%02x' % round(a * 255) if a < 0.99 else '')


def export_all(out_dir, ids):
    import rbxglb
    bpy.ops.wm.read_factory_settings(use_empty=True)
    info = {}
    objs = []
    for hid in ids:
        g = make(hid)
        lo, hi = g.bounds()
        info[hid] = {'lo': lo, 'hi': hi, 'tris': g.tris(), 'pieces': ['%s__%s' % k for k in g.pieces]}
        made = g.to_scene(at=Matrix.Diagonal(Vector((UNIT, UNIT, UNIT, 1.0))))
        for o, (node, slot) in zip(made, list(g.pieces.keys())):
            o.name = '%s_%s__%s' % (hid, node, look(g.slots[slot]))
        objs += made
    rbxglb.turn_for_roblox(objs)
    path = os.path.join(out_dir, 'hats_upload.glb')
    size = rbxglb.export_glb(path)
    json.dump(info, open(os.path.join(out_dir, 'hats.json'), 'w'), indent=1)
    return path, size, info


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0]
    os.makedirs(out_dir, exist_ok=True)
    ids = argv[1:] or HATS
    path, size, info = export_all(out_dir, ids)
    for hid in ids:
        print('HAT', hid, info[hid]['tris'], 'tris', len(info[hid]['pieces']), 'pieces', 'lo', info[hid]['lo'], 'hi', info[hid]['hi'])
    print('WROTE', path, size, 'bytes')
