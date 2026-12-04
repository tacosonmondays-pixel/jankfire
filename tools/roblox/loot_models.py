# The loot containers for the Roblox game: the CRATE (weapon skins), the DUFFEL BAG (hats, effects, kill effects,
# grapples) and the SPRAY CAN (wraps, sprays). Headless Blender, built on the gun kit (gunkit.py, style C: boxes and
# slabs with one crisp chamfer, round tubes with faceted outlines, flat colours, SmoothPlastic) so they sit with the
# guns. Each has a part that opens: the crate's lid on a back hinge, the bag's zip pull and two top flaps, the can's cap.
#   blender -b --factory-startup -P tools/roblox/loot_models.py -- <out_dir>            # loot_upload.glb + loot.json
#   blender -b --factory-startup -P tools/roblox/loot_models.py -- <out_dir> --preview  # + preview renders (Cycles)
#   ... -- <out_dir> --only=spray                                                      # just these (a new can, 3 Dec)
#
# THE LOOK (owner's rules: memories chunky-model-style, less-colourful-look, roblox-port-direction; vault
# Research/Rivals crates and opening.md): a few big chunky masses, every edge chamfered once, a charcoal and steel
# family, ONE muted colour per container so the three are told apart at a glance (the crate's slate panels, the bag's
# olive canvas, the can's pale body) and the house amber on the one thing your eye should go to (the crate's latch, the
# bag's zip pull, the can's cap). No text, no logos, no stickers. Inspired by the polish of Rivals' cases, never a copy.
#
# THE FRAME. studs, Roblox's own frame: x = right, y = up, z = BACK; the FRONT faces -z; the origin is the middle of the
# bottom face. (gunkit.P turns that into Blender's frame and rbxglb.turn_for_roblox makes the upload land as written.)
# PIECES arrive in Studio as MeshParts named "<kind>_<node>__<look>"; a node "<Group>-<name>" belongs to the moving
# group <Group> (Lid, Zip, FlapL, FlapR, Cap). look = p<hex> (SmoothPlastic) / n<hex> (Neon). "glow" pieces are the
# light inside: hidden until the opening pops them. PolishBackup.LootImport builds ReplicatedStorage.JankfireLoot.
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gunkit
from gunkit import Gun, rect
from mathutils import Vector, Matrix, Euler

gunkit.use_style('C')
gunkit.BEV_SEG = 2  # (big containers: a two-step chamfer reads as a soft, cast edge instead of a sharp facet)

# ---- the palette (a step greyer than it looks in Blender: the hub's lamps warm and lift colour)
DARK = '2b2e35'    # near-charcoal: skids, handles, straps, the can's band
FRAME = '3d424c'   # charcoal: the crate's frame and lid
STEEL = '8c929c'   # light steel: guards, rims, the zip track
PALE = 'c8ccd2'    # pale grey: trims
AMBER = 'd9a23c'   # the house accent (Theme's amber, greyed for the lamps)
SLATE = '4c5a6e'   # the crate's colour: slate-blue panels
OLIVE = '5d624e'   # the bag's colour: olive canvas
OLIVE_D = '41453a' # the bag's ends
CAN = 'd4d7dc'     # the can's pale body
GLOW = 'fff4e2'    # the light inside (neon)


def palette(g):
    for name, col, kind in (('dark', DARK, 'p'), ('frame', FRAME, 'p'), ('steel', STEEL, 'p'), ('pale', PALE, 'p'),
                            ('amber', AMBER, 'p'), ('slate', SLATE, 'p'), ('olive', OLIVE, 'p'), ('olived', OLIVE_D, 'p'),
                            ('can', CAN, 'p'), ('glow', GLOW, 'n')):
        g.slot(name, col, kind)


def box(g, piece, x, y, z, bev=0.06):
    g.box(piece, x, y, z, bev=bev)


# ------------------------------------------------------------------------------------------------- the crate
CRATE = dict(w=3.6, h=1.78, d=2.4, lid=0.55)


def crate():
    """a flight case: a charcoal shell with slate panels, steel corner posts the full height, a skid, side handles, a
       thick lid on a back hinge with an amber latch. hollow: open, you see a lit floor inside"""
    g = Gun('crate'); palette(g)
    W, H, D, LH = CRATE['w'] / 2, CRATE['h'], CRATE['d'] / 2, CRATE['lid']
    T_ = 0.2  # wall
    # the shell: a floor and four walls (the ends sit between the long walls; the corner posts cover the joins)
    box(g, 'body__frame', (-W, W), (0.16, 0.62), (-D, D), bev=0.08)
    box(g, 'body__frame', (-W, W), (0.16, H), (-D, -D + T_), bev=0.08)
    box(g, 'body__frame', (-W, W), (0.16, H), (D - T_, D), bev=0.08)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * W, sx * (W - T_)))
        box(g, 'body__frame', (x0, x1), (0.16, H), (-D + T_ - 0.01, D - T_ + 0.01), bev=0.06)
    box(g, 'skid__dark', (-W - 0.05, W + 0.05), (0, 0.24), (-D - 0.05, D + 0.05), bev=0.07)
    # slate panels set into each face, two pressed ribs across the long ones
    for z0, z1 in ((-D - 0.03, -D), (D, D + 0.03)):
        box(g, 'panel__slate', (-W + 0.38, W - 0.38), (0.42, H - 0.26), (z0, z1), bev=0.04)
    for x0, x1 in ((-W - 0.03, -W), (W, W + 0.03)):
        box(g, 'panel__slate', (x0, x1), (0.42, H - 0.26), (-D + 0.36, D - 0.36), bev=0.04)
    for z0, z1 in ((-D - 0.07, -D), (D, D + 0.07)):
        for y in (0.84, 1.18):
            box(g, 'rib__frame', (-W + 0.52, W - 0.52), (y, y + 0.1), (z0, z1), bev=0.03)
    # steel corner posts, the full height (a flight case's extrusions)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x0, x1 = sorted((sx * (W - 0.26), sx * (W + 0.08)))
            z0, z1 = sorted((sz * (D - 0.26), sz * (D + 0.08)))
            box(g, 'guard__steel', (x0, x1), (0.02, H - 0.02), (z0, z1), bev=0.07)
    # side handles: a fat bar on two posts
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (W + 0.02), sx * (W + 0.22)))
        box(g, 'handle__dark', (x0, x1), (1.0, 1.14), (-0.5, 0.5), bev=0.04)
        for z in (-0.46, 0.34):
            box(g, 'handle__dark', (x0, x1), (0.86, 1.14), (z, z + 0.12), bev=0.03)
    # the catch the latch closes on
    box(g, 'catch__steel', (-0.26, 0.26), (H - 0.26, H - 0.08), (-D - 0.1, -D + 0.02), bev=0.03)
    # the light inside (on at the pop): the floor of the case
    box(g, 'glow__glow', (-W + 0.3, W - 0.3), (0.62, 0.66), (-D + 0.3, D - 0.3), bev=0.0)
    # THE LID (hinged at the back top edge): a thick charcoal slab, a slate top panel and lining, steel corner caps,
    # the amber latch
    y0, y1 = H, H + LH
    box(g, 'Lid-shell__frame', (-W - 0.04, W + 0.04), (y0, y1), (-D - 0.04, D + 0.04), bev=0.12)
    box(g, 'Lid-top__slate', (-W + 0.42, W - 0.42), (y1 - 0.02, y1 + 0.04), (-D + 0.38, D - 0.38), bev=0.03)
    box(g, 'Lid-lining__slate', (-W + 0.3, W - 0.3), (y0 - 0.03, y0 + 0.01), (-D + 0.3, D - 0.3), bev=0.02)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x0, x1 = sorted((sx * (W - 0.3), sx * (W + 0.12)))
            z0, z1 = sorted((sz * (D - 0.3), sz * (D + 0.12)))
            box(g, 'Lid-guard__steel', (x0, x1), (y0 + 0.06, y1 + 0.06), (z0, z1), bev=0.07)
    box(g, 'Lid-latch__amber', (-0.34, 0.34), (H - 0.2, y0 + 0.42), (-D - 0.2, -D - 0.04), bev=0.05)
    box(g, 'Lid-latchbar__dark', (-0.18, 0.18), (H - 0.12, H + 0.02), (-D - 0.24, -D - 0.18), bev=0.02)
    for x in (-W + 0.75, W - 0.75):
        g.cyl('hinge__steel', 0.1, (x - 0.3, H, D + 0.06), (x + 0.3, H, D + 0.06), sides=8, bev=0.02)
    info = {'open': 'hinge', 'height': H + LH,
            'groups': {'Lid': {'hinge': [0, H, D + 0.06], 'angle': 108}}}
    return g, info


# ------------------------------------------------------------------------------------------------- the duffel bag
def loaf(zh, h, r_top, r_bot, n=9):
    """the bag's cross-section [(z, y)]: a flat bottom, round shoulders, a round top (z = depth, y = height)"""
    pts = []
    def arc(cz, cy, r, a0, a1):
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cz + r * math.cos(a), cy + r * math.sin(a)))
    arc(zh - r_bot, r_bot, r_bot, -90, 0)
    arc(zh - r_top, h - r_top, r_top, 0, 90)
    arc(-zh + r_top, h - r_top, r_top, 90, 180)
    arc(-zh + r_bot, r_bot, r_bot, 180, 270)
    out = []
    for p in pts:
        if not out or (abs(out[-1][0] - p[0]) > 1e-6 or abs(out[-1][1] - p[1]) > 1e-6): out.append(p)
    return out


def clip(poly, keep):
    """Sutherland-Hodgman: the part of a closed outline where keep(p) >= 0 (keep is linear)"""
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ka, kb = keep(a), keep(b)
        if ka >= 0: out.append(a)
        if (ka >= 0) != (kb >= 0):
            t = ka / (ka - kb)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def ccw(poly):
    s = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if s > 0 else poly[::-1]


def bag(seg=9, strapw=0.26):
    """a barrel duffel: olive canvas round on top, flat underneath, darker round end panels, two dark straps under
       it, a handle on each top flap, a steel zip track along the top with the amber pull. it opens down the zip:
       the pull runs end to end, then the two top flaps fall open to either side; hollow, lit inside"""
    g = Gun('bag'); palette(g)
    L, ZH, H = 1.85, 0.95, 1.8    # half length (x), half depth (z), height
    CUT = 1.22                    # where the flaps hinge (the top opens above this)
    WALL = 0.2
    sec = loaf(ZH, H, 0.92, 0.36, n=seg)
    top = clip(sec, lambda p: p[1] - CUT)
    front = ccw(clip(top, lambda p: -p[0] - 0.02))    # z < 0: the front flap (FlapL)
    back = ccw(clip(top, lambda p: p[0] - 0.02))      # z > 0: the back flap (FlapR)
    floor = ccw(clip(sec, lambda p: (CUT - 0.36) - p[1]))
    band = clip(clip(sec, lambda p: p[1] - (CUT - 0.38)), lambda p: (CUT - 0.005) - p[1])
    wallF = ccw(clip(band, lambda p: -(ZH - WALL) - p[0]))
    wallB = ccw(clip(band, lambda p: p[0] - (ZH - WALL)))
    LEN = 2 * L - 0.3
    g.prism('body__olive', floor, LEN, bev=0.06)
    g.prism('body__olive', wallF, LEN, bev=0.03)
    g.prism('body__olive', wallB, LEN, bev=0.03)
    g.prism('FlapL-canvas__olive', front, LEN, bev=0.05)
    g.prism('FlapR-canvas__olive', back, LEN, bev=0.05)
    # piping along the seam where each flap meets the body (a darker welt)
    for sz in (-1, 1):
        zz = min(p[0] for p in top) if sz < 0 else max(p[0] for p in top)
        z0, z1 = sorted((zz - sz * 0.05, zz + sz * 0.06))
        g.box('piping__olived', (-L + 0.2, L - 0.2), (CUT - 0.07, CUT + 0.02), (z0, z1), bev=0.025)
    # the round end panels, a touch bigger than the section, full height: they stay put when it opens
    big = [(z * 1.04, y * 1.025 - 0.02) for z, y in sec]
    for sx in (-1, 1):
        g.prism('end__olived', big, 0.18, x=sx * (L - 0.06), bev=0.06)
        g.cyl('ring__steel', 0.16, (sx * (L + 0.02), 0.98, 0), (sx * (L + 0.14), 0.98, 0), sides=8, bev=0.025)
    # two dark straps round the underside, up to the seam
    strap = ccw([(z * 1.045, y * 1.02 - 0.015) for z, y in clip(sec, lambda p: (CUT - 0.04) - p[1])])
    for x in (-0.98, 0.98):
        g.prism('strap__dark', strap, strapw, x=x, bev=0.03)
    # a pale scuff band round the bottom
    base = ccw([(z * 1.03, y - 0.005) for z, y in clip(sec, lambda p: 0.3 - p[1])])
    g.prism('band__pale', base, LEN - 0.04, bev=0.03)
    # the zip: a steel track along the top where the flaps meet, and the amber pull that runs along it
    g.box('track__steel', (-L + 0.25, L - 0.25), (H - 0.07, H + 0.02), (-0.06, 0.06), bev=0.02)
    g.box('Zip-pull__amber', (-L + 0.24, -L + 0.52), (H - 0.03, H + 0.11), (-0.13, 0.13), bev=0.035)
    g.box('Zip-tab__amber', (-L + 0.3, -L + 0.46), (H + 0.03, H + 0.08), (-0.5, -0.12), bev=0.02)
    # a handle on each flap: a fat loop standing off the canvas near the top
    for flap, sz in (('FlapL', -1), ('FlapR', 1)):
        z0, z1 = sorted((sz * 0.3, sz * 0.44))
        for x in (-0.66, 0.52):
            g.box(flap + '-handle__dark', (x, x + 0.14), (H - 0.22, H + 0.16), (z0, z1), bev=0.03)
        g.box(flap + '-handle__dark', (-0.66, 0.66), (H + 0.06, H + 0.2), (z0, z1), bev=0.04)
    # the light inside
    g.box('glow__glow', (-L + 0.4, L - 0.4), (CUT - 0.37, CUT - 0.33), (-ZH + 0.3, ZH - 0.3), bev=0.0)
    # the canvas shades round (soft cloth), its flat ends stay crisp
    for (node, slot), bm in g.pieces.items():
        if slot in ('olive', 'olived', 'dark', 'pale') and node.split('-')[-1] in ('body', 'canvas', 'end', 'strap', 'band'):
            bm.normal_update()
            for f in bm.faces:
                f.smooth = abs(f.normal.x) < 0.5
            for e in bm.edges:
                fs = e.link_faces
                e.smooth = len(fs) == 2 and fs[0].smooth and fs[1].smooth
    zl = min(p[0] for p in top if abs(p[1] - CUT) < 1e-6)
    zr = max(p[0] for p in top if abs(p[1] - CUT) < 1e-6)
    info = {'open': 'flap', 'height': H + 0.2, 'run': 2 * L - 0.76,
            'groups': {'FlapL': {'hinge': [0, CUT, zl], 'angle': -80}, 'FlapR': {'hinge': [0, CUT, zr], 'angle': 80},
                       'Zip': {}}}
    return g, info


# ------------------------------------------------------------------------------------------------- the spray can
def lathe(g, piece, prof, sides=32, tilt=None, keep=False):
    """a turned solid about the can's axis (y up): prof = [(r, y)] from the bottom centre round the outline to the top
       centre (r = 0 at both ends). one continuous surface, so a shoulder flows out of its body with no seam; its curved
       faces shade smooth, a flat end stays crisp. tilt = (y_from, slope, dx, dz): everything above y_from falls by
       slope per stud toward the direction (dx, dz), so a top slopes down to its nozzle"""
    bm = bmesh.new()
    rings = []
    off = math.pi / sides
    def at(x, y, z):
        # (the top falls toward the direction (dx, dz): the nozzle's)
        if tilt and y >= tilt[0]: y -= tilt[1] * (x * tilt[2] + z * tilt[3])
        return gunkit.P(x, y, z)
    for r, y in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(at(0, y, 0))])
        else:
            rings.append([bm.verts.new(at(r * math.cos(off + 2 * math.pi * i / sides), y, r * math.sin(off + 2 * math.pi * i / sides)))
                          for i in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new([a[0], b[i], b[j]])
            elif len(b) == 1: bm.faces.new([a[i], a[j], b[0]])
            else: bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if keep: return bm
    up = Vector(gunkit.P(0, 1, 0)).normalized()
    g._add(piece, bm, smooth=lambda f: abs(f.normal.dot(up)) < 0.97)


def turned(prof, c, n, sides=24):
    """a closed solid turned about an axis through c along n (both in the can's frame): prof = [(r, d)], d along n
       from c, r = 0 at both ends. (a cutter for cut())"""
    n = Vector(n).normalized()
    u = n.cross(Vector((0, 1, 0)))
    if u.length < 1e-6: u = n.cross(Vector((1, 0, 0)))
    u.normalize(); v = n.cross(u)
    bm = bmesh.new(); rings = []
    for r, d in prof:
        if r < 1e-6: rings.append([bm.verts.new(gunkit.P(*(Vector(c) + n * d)))])
        else:
            rings.append([bm.verts.new(gunkit.P(*(Vector(c) + n * d + (u * math.cos(2 * math.pi * i / sides) + v * math.sin(2 * math.pi * i / sides)) * r)))
                          for i in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            if len(a) == 1: bm.faces.new([a[0], b[i], b[j]])
            elif len(b) == 1: bm.faces.new([a[i], a[j], b[0]])
            else: bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def cut(g, piece, solid, cutter):
    """solid minus cutter (two bmeshes, exact boolean), folded into the piece; smooth like a lathe's"""
    obs = []
    for nm, bm in (('solid', solid), ('cutter', cutter)):
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
    m = obs[0].modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = obs[1]
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obs[0].evaluated_get(dg))
    for ob in obs:
        d = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(d)
    bm = bmesh.new(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    up = Vector(gunkit.P(0, 1, 0)).normalized()
    g._add(piece, bm, smooth=lambda f: abs(f.normal.dot(up)) < 0.97)


def spray(xmas=False):
    """an aerosol can that reads as one at card size (3 Dec 2026, main: the capped can read as a battery, its nozzle
       hidden under the cap). CAP OFF: a charcoal body turned in one piece with a rolled bottom rim, a steel domed
       shoulder narrowing to a rolled bead and the valve cup, and on top the actuator in the house amber (each spray
       set's colour) with its nozzle facing front (-z), a dark orifice in it. one amber and two pale stripes as before.
       The actuator is the moving group "Cap": the opening pops it off and the light inside shows at the valve.
       Same footprint and height as the capped can (radius 0.62 + the stripes, 3.56 tall), the pivot the middle of
       the bottom face"""
    g = Gun('spray'); palette(g)
    # (the pieces fuse by colour: every steel part is one body, every pale part one, the bands one, so the can is one
    #  turned piece in four colours, not a stack of parts; the actuator and its orifice stay their own: they pop off)
    R = 0.60   # the body's radius (a real can's 3:1 at 3.56 tall)
    BT = 2.80  # the body's top: the seam bead, where the dome starts
    up = lambda y0, y1: ((0, y0, 0), (0, y1, 0))
    def band(piece, ro, y0, y1, e=0.012, ri=R - 0.015):
        # a raised band turned round the body: an open tube whose outer edges round over (smooth sides, no facets)
        lathe(g, piece, [(ri, y0), (ro - e, y0), (ro - e * 0.3, y0 + e * 0.3), (ro, y0 + e), (ro, y1 - e),
                         (ro - e * 0.3, y1 - e * 0.3), (ro - e, y1), (ri, y1)], sides=48)
    # the foot: the can's chime, a distinct steel ring standing a little proud of the body with a tight bevel
    lathe(g, 'shell__steel', [(0, 0.0), (0.54, 0.0), (0.590, 0.006), (0.612, 0.022), (0.619, 0.040), (0.619, 0.104),
                              (0.613, 0.120), (0.598, 0.131), (0, 0.131)], sides=48)
    # the body
    lathe(g, 'body__dark', [(0, 0.12), (R - 0.004, 0.12), (R, 0.135), (R, BT + 0.01), (0, BT + 0.01)], sides=48)
    # the seam: a round rolled bead where the dome is crimped on, just proud of the body
    band('shell__steel', R + 0.024, BT - 0.04, BT + 0.04, e=0.03, ri=R - 0.03)
    # the dome: a round shoulder off the seam running into a shallow cone up to the valve cup
    DH, RW = 0.35, 0.30
    prof = [(0, BT - 0.01), (R - 0.004, BT - 0.01)]
    for i in range(1, 13):
        s = i / 12
        prof.append((R - 0.004 - (R - 0.004 - RW) * s, BT + DH * (0.55 * math.sqrt(s) + 0.45 * s)))
    prof.append((0, BT + DH))
    lathe(g, 'shell__steel', prof, sides=48)
    # the valve cup: a bright rolled ring (half the can's width) sitting on the dome, its own tier between the grey
    # dome and the coloured button, the cup sunk inside it
    CT = BT + DH + 0.10  # the cup ring's top
    band('trim__pale', 0.30, BT + DH - 0.035, CT, e=0.035, ri=0.215)
    lathe(g, 'trim__pale', [(0, BT + DH - 0.02), (0.22, BT + DH - 0.02), (0.22, CT - 0.04), (0, CT - 0.04)], sides=32)
    g.cyl('glow__glow', 0.17, *up(CT - 0.04, CT - 0.034), sides=24, bev=0.0)
    # the stripes, almost flush like a label: the set's colour as a broad band up top edged right on by two pale
    # stripes, and a thin band low down
    if xmas:
        pass  # (the Christmas can has no bands: its candy-cane stripes run the whole body, rim to shoulder: sprayxmas)
    else:
        band('band__amber', R + 0.006, 0.80, 0.90, e=0.006)
        band('trim__pale', R + 0.004, 1.94, 2.01, e=0.005)
        band('band__amber', R + 0.006, 2.01, 2.41, e=0.006)
        band('trim__pale', R + 0.004, 2.41, 2.48, e=0.005)
    # THE ACTUATOR (group Cap): a round button on the cup (a third of the can's width), a dished finger pad on top
    # sloping down to the nozzle; the orifice a near-black hole cut flush into its wall with a small chamfered mouth.
    # It faces the front (-z) turned 28 degrees toward -x: the shop and the reveal show the can from the front-left
    # (yaw pi - 0.55, the camera 31.5 degrees round), so you look straight into the hole
    A0 = CT - 0.04
    AH = 0.33 * (1.3 if xmas else 1.0)
    th = math.radians(-28)
    dx, dz = math.sin(th), -math.cos(th)
    AR = 0.198 * (1.38 if xmas else 1.0)  # (the Christmas can's green button a size up)
    act = lathe(g, 'Cap-act__amber', [(0, A0), (AR - 0.018, A0), (AR - 0.004, A0 + 0.012), (AR, A0 + 0.036), (AR, A0 + AH - 0.04),
                                      (AR - 0.005, A0 + AH - 0.016), (AR - 0.02, A0 + AH - 0.002), (AR - 0.05, A0 + AH + 0.002),
                                      (0.11, A0 + AH - 0.022), (0.05, A0 + AH - 0.034), (0, A0 + AH - 0.037)],
                sides=48, tilt=(A0 + 0.22, 0.12, dx, dz), keep=True)
    ny = A0 + AH * 0.55
    HR = 0.05
    cutter = turned([(0, AR - 0.09), (HR, AR - 0.09), (HR, AR - 0.02), (HR + 0.022, AR + 0.002), (HR + 0.05, AR + 0.04), (0, AR + 0.04)],
                    (0, ny, 0), (dx, 0, dz), sides=24)
    cut(g, 'Cap-act__amber', act, cutter)
    g.cyl('Cap-hole__dark', HR + 0.002, (dx * (AR - 0.095), ny, dz * (AR - 0.095)), (dx * (AR - 0.05), ny, dz * (AR - 0.05)), sides=24, bev=0.0)
    # (3.56 tall with the finger pad's raised back edge, as the capped can was)
    info = {'open': 'pop', 'height': 3.56, 'groups': {'Cap': {'hinge': [0, round(ny, 4), 0]}}}
    return g, info


# ------------------------------------------------------------------------------------------------- Christmas (4 Dec 2026)
# The event shop's three (the owner: "custom case and spray and duffel bag stuff for an event shop!"; the plan:
# side-session-notes .../event-xmas/PLAN.md). Each is its family's model in the event's colours plus one festive mark:
# the case wrapped as a present (a ribbon both ways, a bow that lifts with the lid), the bag in red canvas with green
# ends and white trim, the can white with candy-cane spirals and a green button. No amber anywhere: LootTable.tint
# would turn it the event's red
XRED, XGREEN, XGREEN_D, XWHITE = 'a8282f', '2f7048', '245a39', 'ece8e0'  # (one red, one green (and a darker), one off-white across the three)


def reslot(g, node, old, new):
    """move one node's piece to another colour slot (a piece shares its slot with others: recolour would change all)"""
    key = (node, old)
    if key not in g.pieces: return
    bm = g.pieces.pop(key)
    if (node, new) in g.pieces:
        me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); bm.free()
        g.pieces[(node, new)].from_mesh(me); bpy.data.meshes.remove(me)
    else:
        g.pieces[(node, new)] = bm


def teardrop(g, piece, c, n, length, width, flat, side):
    """a bow's loop, closed: a teardrop from the knot c out along n (length), round across (width), squashed to `flat`
       of that toward `side` (the depth)"""
    n = Vector(n).normalized()
    v = Vector(side)
    v = (v - n * v.dot(n)).normalized()
    u = n.cross(v).normalized()
    bm = bmesh.new()
    rings = []
    K, S_ = 12, 24
    for k in range(K + 1):
        s = k / K
        r = width * math.sin(math.pi * s) ** 0.5 * (0.4 + 0.6 * s ** 0.5)  # (full and round at the far end, pinched at the knot)
        d = length * s
        if k == 0 or k == K:
            rings.append([bm.verts.new(gunkit.P(*(Vector(c) + n * d)))])
            continue
        rings.append([bm.verts.new(gunkit.P(*(Vector(c) + n * d + (u * math.cos(2 * math.pi * j / S_) * r + v * math.sin(2 * math.pi * j / S_) * r * flat))))
                      for j in range(S_)])
    for a, b in zip(rings, rings[1:]):
        for j in range(S_):
            j2 = (j + 1) % S_
            if len(a) == 1: bm.faces.new([a[0], b[j], b[j2]])
            elif len(b) == 1: bm.faces.new([a[j], a[j2], b[0]])
            else: bm.faces.new([a[j], a[j2], b[j2], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g._add(piece, bm, smooth=lambda f: True)


def bend_line(pts, n=8):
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


def flatband(g, piece, centres, acr_of, w, thick, closed):
    """a flat ribbon band along a line of centres: w wide (along acr_of(k)) and thick thick; each of its four sides
       its own strip, so it shades smooth along its length and stays crisp at its edges (a ribbon, not a tube)"""
    n = len(centres)
    cs = []
    for k in range(n):
        p0 = centres[k - 1] if (closed or k > 0) else centres[k]
        p1 = centres[(k + 1) % n] if (closed or k < n - 1) else centres[k]
        tg = (p1 - p0).normalized()
        a = acr_of(k)
        a = (a - tg * a.dot(tg)).normalized()
        nr = tg.cross(a).normalized()
        q = centres[k]
        cs.append([q + a * sa * w / 2 + nr * sb * thick / 2 for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    bm = bmesh.new()
    m = n if closed else n - 1
    for j in range(4):
        j2 = (j + 1) % 4
        col = [(bm.verts.new(gunkit.P(*cs[k][j])), bm.verts.new(gunkit.P(*cs[k][j2]))) for k in range(n)]
        for k in range(m):
            a_, b_ = col[k], col[(k + 1) % n]
            bm.faces.new([a_[0], a_[1], b_[1], b_[0]])
    if not closed:
        for k in (0, n - 1):
            vs = [bm.verts.new(gunkit.P(*c)) for c in cs[k]]
            bm.faces.new(vs if k == 0 else vs[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g._add(piece, bm, smooth=lambda f: True)


def bandloop(g, piece, c, out, up_, length, height, w, thick, n=36):
    """a bow's loop: a flat ribbon band bent round a teardrop from the knot c, reaching `length` along `out` and
       `height` toward up_ (the loop's plane holds out and up_; the band's width is across it)"""
    o = Vector(out).normalized(); u = Vector(up_); u = (u - o * u.dot(o)).normalized()
    acr = o.cross(u).normalized()
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        x = length * 0.5 * (1 - math.cos(a))
        y = height * 0.5 * math.sin(a) * (0.35 + 0.65 * (1 - math.cos(a)) / 2)
        pts.append(Vector(c) + o * x + u * y)
    flatband(g, piece, pts, lambda k: acr, w, thick, True)


def ribbon_tail(g, piece, path, w, thick, notch=0.12):
    """a ribbon tail: a flat band lying face up along a path, a single clean V cut into its far end"""
    P_ = [Vector(p) for p in bend_line(path, 8)]
    flatband(g, piece, P_[:-1], lambda k: (P_[min(len(P_) - 1, k + 1)] - P_[max(0, k - 1)]).normalized().cross(Vector((0, 1, 0))), w, thick, False)
    # the V: two short prongs past the band's end
    pa, pb = P_[-2], P_[-1]
    tg = (pb - pa).normalized()
    side = tg.cross(Vector((0, 1, 0))).normalized()
    up = side.cross(tg).normalized()
    if up.y < 0: up = -up
    bm = bmesh.new()
    for s_ in (-1, 1):
        base0 = pa + side * s_ * w / 2
        base1 = pa + side * s_ * 0.02
        tip = pb + side * s_ * w / 2 + tg * 0.04
        vs = [bm.verts.new(gunkit.P(*(q + up * dz))) for q in (base0, base1, tip) for dz in (-thick / 2, thick / 2)]
        bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g._add(piece, bm, smooth=None)


def cratexmas():
    """the Christmas Case: the crate wrapped as a present. a red box, a green lid (its inset a darker green), an
       off-white ribbon round it front to back and over the lid both ways (no latch: the ribbon runs on unbroken), a
       bow of two ribbon loops and two tails. the lid's ribbon and the bow are the Lid group: they lift with it"""
    g, info = crate()
    g.slot('xred', XRED); g.slot('xgreen', XGREEN); g.slot('xgreend', XGREEN_D); g.slot('xwhite', XWHITE)
    reslot(g, 'panel', 'slate', 'xred')
    reslot(g, 'Lid-top', 'slate', 'xgreend')
    reslot(g, 'Lid-lining', 'slate', 'xred')
    reslot(g, 'Lid-shell', 'frame', 'xgreen')
    reslot(g, 'Lid-guard', 'steel', 'xgreen')
    g.drop('Lid-latch', 'Lid-latchbar', 'catch')  # (a present has no latch: the ribbon is what you undo)
    W, H, D, LH = CRATE['w'] / 2, CRATE['h'], CRATE['d'] / 2, CRATE['lid']
    y1 = H + LH
    RW = 0.38
    # the ribbon on the body: down the front and the back, flush on the panels and round under the skid's top
    box(g, 'ribbon__xwhite', (-RW / 2, RW / 2), (0.22, H), (-D - 0.07, -D - 0.02), bev=0.025)
    box(g, 'ribbon__xwhite', (-RW / 2, RW / 2), (0.22, H), (D + 0.02, D + 0.07), bev=0.025)
    # down both end faces too (the lid's side-to-side band carries on to the base), split round the side handle
    for x0, x1 in ((-W - 0.07, -W - 0.02), (W + 0.02, W + 0.07)):
        box(g, 'ribbon__xwhite', (x0, x1), (0.22, 0.84), (-RW / 2, RW / 2), bev=0.025)
        box(g, 'ribbon__xwhite', (x0, x1), (1.16, H), (-RW / 2, RW / 2), bev=0.025)
    # on the lid: over the top both ways, each end bent down over the lid's rim to its bottom edge
    box(g, 'Lid-ribbon__xwhite', (-W - 0.08, W + 0.08), (y1 + 0.01, y1 + 0.07), (-RW / 2, RW / 2), bev=0.03)
    box(g, 'Lid-ribbon__xwhite', (-RW / 2, RW / 2), (y1 + 0.01, y1 + 0.07), (-D - 0.08, D + 0.08), bev=0.03)
    for x0, x1 in ((-W - 0.09, -W - 0.03), (W + 0.03, W + 0.09)):
        box(g, 'Lid-ribbon__xwhite', (x0, x1), (H + 0.01, y1 + 0.06), (-RW / 2, RW / 2), bev=0.03)
    for z0, z1 in ((-D - 0.09, -D - 0.03), (D + 0.03, D + 0.09)):
        box(g, 'Lid-ribbon__xwhite', (-RW / 2, RW / 2), (H + 0.01, y1 + 0.06), (z0, z1), bev=0.03)
    # the bow: a knot block, two ribbon loops tipped back 40 degrees and splayed 25 out, two smooth tails with one S
    # each toward the front-left, notched
    yb = y1 + 0.07
    kc = Vector((0, yb + 0.16, 0))
    box(g, 'Lid-bow__xwhite', (-0.23, 0.23), (yb - 0.01, yb + 0.33), (-0.2, 0.2), bev=0.07)
    for sx in (-1, 1):
        out = Vector((sx * math.cos(math.radians(25)), 0.42, 0.3))
        upv = Vector((0, math.cos(math.radians(40)), math.sin(math.radians(40))))
        bandloop(g, 'Lid-bow__xwhite', kc + Vector((sx * 0.18, 0, 0)), out, upv, 0.86, 0.62, 0.31, 0.07)
    for (end, w) in (((-0.92, y1 - 0.25, -D - 0.12), 0.3), ((-0.36, y1 - 0.3, -D - 0.12), 0.28)):
        ribbon_tail(g, 'Lid-bow__xwhite', [tuple(kc + Vector((0, -0.12, -0.12))), (end[0] * 0.35, yb + 0.05, -D * 0.45),
                                         (end[0] * 0.75, yb + 0.01, -D + 0.1), end], w, 0.05)
    info = dict(info)
    info['height'] = round(yb + 0.95, 2)
    return g, info


def ringtube(g, piece, path, r, bumps=0, amp=0.0, sides=16):
    """a round tube round a closed loop of points (x, y, z), its radius swelling `bumps` times round by `amp`"""
    bm = bmesh.new()
    P_ = [Vector(p) for p in path]
    N = len(P_)
    ctr = sum(P_, Vector()) / N
    rings = []
    for i in range(N):
        t_ = (P_[(i + 1) % N] - P_[i - 1]).normalized()
        out = (P_[i] - ctr); out = (out - t_ * out.dot(t_)).normalized()
        b = t_.cross(out).normalized()
        rr = r * (1 + amp * math.cos(bumps * 2 * math.pi * i / N))
        rings.append([bm.verts.new(gunkit.P(*(P_[i] + (out * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * rr))) for k in range(sides)])
    for i in range(N):
        a, c = rings[i], rings[(i + 1) % N]
        for k in range(sides):
            k2 = (k + 1) % sides
            bm.faces.new([a[k], a[k2], c[k2], c[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g._add(piece, bm, smooth=lambda f: True)


def bagxmas():
    """the Christmas Duffel Bag: red canvas (finer, so it shades round), green domed ends sitting inside fat off-white
       fur cuffs with soft bumps, green handles, the straps, bottom trim and zip pull off-white"""
    g, info = bag(seg=18, strapw=0.34)
    g.recolour(olive=XRED, olived=XGREEN, pale=XWHITE, amber=XWHITE)
    g.slot('xwhite', XWHITE); g.slot('xgreen', XGREEN)
    reslot(g, 'strap', 'dark', 'xwhite')
    g.drop('ring')
    reslot(g, 'track', 'steel', 'xwhite')
    # the end buttons twice the size, on the domes' crowns
    for sx in (-1, 1):
        g.cyl('ring__xwhite', 0.3, (sx * 1.93, 0.98, 0), (sx * 2.05, 0.98, 0), sides=20, bev=0.04)
    # a Santa pom-pom hanging off the zip pull on a short cord (the Zip group: it runs with it)
    px_, py_, pz_ = -1.85 + 0.38, 1.8 - 0.22, -0.42
    g.box('Zip-cord__xwhite', (px_ - 0.025, px_ + 0.025), (py_ + 0.05, 1.8 + 0.08), (-0.2, -0.13), bev=0.01)
    g.box('Zip-cord__xwhite', (px_ - 0.025, px_ + 0.025), (py_ + 0.05, py_ + 0.1), (pz_, -0.13), bev=0.01)
    for (dx, dy, dz, r_) in ((0, 0, 0, 0.17), (0.07, 0.05, -0.04, 0.12), (-0.07, 0.04, -0.05, 0.12), (0.02, -0.07, -0.05, 0.12), (-0.03, 0.08, 0.04, 0.11)):
        g.ball('Zip-pom__xwhite', r_, (px_ + dx, py_ + dy, pz_ + dz), sub=2)
    # (the zip starts clear of the fat cuff, so the pull and its tag show: the whole Zip group in by ZIN, its run
    # shorter by twice that)
    ZIN = 0.38
    for (node, slot), bm_ in g.pieces.items():
        if node.startswith('Zip-'):
            bmesh.ops.translate(bm_, vec=gunkit.P(ZIN, 0, 0), verts=bm_.verts)
    info = dict(info)
    info['run'] = round(info['run'] - 2 * ZIN, 3)
    for flap in ('FlapL', 'FlapR'):
        reslot(g, flap + '-handle', 'dark', 'xgreen')
    g.drop('end')
    L, ZH, H = 1.85, 0.95, 1.8
    sec = loaf(ZH, H, 0.92, 0.36, n=18)
    cy = H / 2
    for sx in (-1, 1):
        # the end: the section a little smaller, a slab and a dome pushed out from it
        x0 = sx * (L - 0.16)
        small = [(z * 0.95, cy + (y - cy) * 0.95) for z, y in sec]
        g.prism('end__olived', ccw(small), 0.2, x=x0, bev=0.05)
        bm = bmesh.new()
        rings = []
        for k, (s, d) in enumerate(((1.0, 0.0), (0.86, 0.08), (0.62, 0.15), (0.32, 0.19), (0.0, 0.2))):
            xx = x0 + sx * (0.1 + d)
            if s == 0.0:
                rings.append([bm.verts.new(gunkit.P(xx, cy, 0.0))]); continue
            rings.append([bm.verts.new(gunkit.P(xx, cy + (y - cy) * s, z * s)) for z, y in small])
        M_ = len(small)
        for a, b in zip(rings, rings[1:]):
            for j in range(M_):
                j2 = (j + 1) % M_
                if len(b) == 1: bm.faces.new([a[j], a[j2], b[0]])
                else: bm.faces.new([a[j], a[j2], b[j2], b[j]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g._add('end__olived', bm, smooth=lambda f: True)
        # the fur cuff: a fat bumpy ring round the bag where the red meets the end
        path = [(sx * (L - 0.3), cy + (y - cy) * 1.0, z * 1.0) for z, y in sec]
        ringtube(g, 'cuff__xwhite', path, 0.18, bumps=11, amp=0.15, sides=20)
    return g, info


def helix(g, piece, r_in, r_out, y0, y1, turns, w, phase, steps=160):
    """a stripe wound round the can's axis from y0 to y1 (its bottom edge), w tall, standing between r_in and r_out"""
    bm = bmesh.new()
    rows = []
    for i in range(steps + 1):
        t = i / steps
        a = phase + turns * 2 * math.pi * t
        y = y0 + (y1 - y0 - w) * t
        rows.append([bm.verts.new(gunkit.P(r * math.cos(a), y + dy, r * math.sin(a))) for r, dy in ((r_out, 0), (r_out, w), (r_in, w), (r_in, 0))])
    for a_, b_ in zip(rows, rows[1:]):
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new([a_[k], b_[k], b_[k2], a_[k2]])
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    up = Vector(gunkit.P(0, 1, 0)).normalized()
    # (only the outer face shades smooth: the stripe's thin edges stay crisp, or they smear into the white)
    g._add(piece, bm, smooth=lambda f: abs(f.normal.dot(up)) < 0.45)


def helix_bm(r_in, r_out, y0, y1, turns, w, phase, steps=200):
    """helix()'s stripe as a bmesh, to cut before it's added"""
    bm = bmesh.new()
    rows = []
    for i in range(steps + 1):
        tt = i / steps
        a = phase + turns * 2 * math.pi * tt
        y = y0 + (y1 - y0 - w) * tt
        rows.append([bm.verts.new(gunkit.P(r * math.cos(a), y + dy, r * math.sin(a))) for r, dy in ((r_out, 0), (r_out, w), (r_in, w), (r_in, 0))])
    for a_, b_ in zip(rows, rows[1:]):
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new([a_[k], b_[k], b_[k2], a_[k2]])
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def sprayxmas():
    """the Christmas Spray Can: white, three broad red candy-cane stripes wound between two broad red bands, a bigger
       green button and a green ring at the shoulder seam"""
    g, info = spray(xmas=True)
    g.slot('xred', XRED); g.slot('xgreen', XGREEN); g.slot('xwhite', XWHITE)
    reslot(g, 'body', 'dark', 'xwhite')
    reslot(g, 'band', 'amber', 'xred')
    reslot(g, 'Cap-act', 'amber', 'xgreen')
    g.recolour(steel='d9d4c9')  # (the dome and foot a warm light grey, near the family's off-white)
    for i in range(4):
        ph = i * math.pi / 2
        # (a true candy cane: four red stripes at about 35 degrees, red as wide as white, a thin green pin on each one's
        # lower edge, running the whole body; their ends hidden under the green rim and the green shoulder ring)
        for piece, y0, w in (('band__xred', -0.8, 0.29), ('pin__xgreen', -0.84, 0.04)):
            stripe = helix_bm(0.5985, 0.6025, y0, y0 + 2.64 * 1.7 + w, 1.7, w, ph)
            for co, keep in ((0.12, 'below'), (2.76, 'above')):
                geom = stripe.verts[:] + stripe.edges[:] + stripe.faces[:]
                bmesh.ops.bisect_plane(stripe, geom=geom, plane_co=gunkit.P(0, co, 0), plane_no=gunkit.P(0, 1, 0),
                                       clear_inner=(keep == 'below'), clear_outer=(keep == 'above'))
            up = Vector(gunkit.P(0, 1, 0)).normalized()
            g._add(piece, stripe, smooth=lambda f: abs(f.normal.dot(up)) < 0.45)
    # the bottom rim green (the foot under its own green skin), so the stripes end on green at both ends
    lathe(g, 'rim__xgreen', [(0, -0.002), (0.545, -0.002), (0.595, 0.004), (0.617, 0.021), (0.626, 0.04), (0.626, 0.104), (0.62, 0.124),
                             (0.603, 0.136), (0, 0.136)], sides=48)
    # the shoulder ring: a fat rolled bead seated on the seam, no gap
    lathe(g, 'seam__xgreen', [(0.59, 2.715), (0.632, 2.715), (0.655, 2.735), (0.664, 2.8), (0.655, 2.865), (0.632, 2.885), (0.59, 2.885)], sides=48)
    # the holly: two flat pointed leaves (three points a side) lying on the dome in a V, three berries at their foot;
    # off the nozzle's line toward the left, facing the shop's camera
    a0 = math.radians(-150)
    radial = Vector((math.cos(a0), 0.0, math.sin(a0)))
    tang = Vector((-math.sin(a0), 0.0, math.cos(a0)))
    base = Vector((0.36 * math.cos(a0), 3.075, 0.36 * math.sin(a0)))
    nrm = (radial * 0.62 + Vector((0, 0.78, 0))).normalized()  # (the dome's normal there)
    downhill = (radial - nrm * radial.dot(nrm)).normalized()
    for sgn in (-1, 1):
        ang = math.radians(42) * sgn
        dirv = (downhill * math.cos(ang) + tang * math.sin(ang)).normalized()
        dirv = (dirv - nrm * dirv.dot(nrm)).normalized()
        side = nrm.cross(dirv).normalized()
        L_, W_ = 0.5, 0.11
        one = []
        for k in range(13):
            s_ = k / 12
            spike = 1.0 + 0.32 * max(0.0, math.cos(2 * math.pi * (s_ * 3.0 - 0.75))) if 0.12 < s_ < 0.9 else 1.0
            one.append((s_ * L_, W_ * math.sin(math.pi * s_) ** 0.85 * spike))
        outline = one + [(x, -y) for x, y in one[-2:0:-1]]
        bm = bmesh.new()
        def pt(x, y, dz): return gunkit.P(*(base + dirv * (x + 0.03) + side * y + nrm * (dz + 0.012 + 0.03 * (x / L_) ** 2)))
        top = [bm.verts.new(pt(x, y, 0.024)) for x, y in outline]
        bot = [bm.verts.new(pt(x, y, -0.024)) for x, y in outline]
        bm.faces.new(top); bm.faces.new(bot[::-1])
        m_ = len(outline)
        for k in range(m_):
            k2 = (k + 1) % m_
            bm.faces.new([top[k], bot[k], bot[k2], top[k2]])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g._add('holly__xgreen', bm, smooth=None)
    for off in ((0.0, 0.0), (0.075, 0.05), (-0.075, 0.05)):
        c_ = base + tang * off[0] + downhill * off[1] + nrm * 0.06
        g.ball('holly__xred', 0.062, tuple(c_), sub=2)
    return g, info


BUILD = {'crate': crate, 'bag': bag, 'spray': spray, 'cratexmas': cratexmas, 'bagxmas': bagxmas, 'sprayxmas': sprayxmas}


# ------------------------------------------------------------------------------------------------- out
def look(slot):
    return ('n' if slot['kind'] == 'n' else 'p') + slot['color']


def to_scene(kind, at=Matrix.Identity(4), opened=0.0):
    """the container's pieces as objects (opened 0..1 poses its moving groups: previews only)"""
    g, info = BUILD[kind]()
    made = g.to_scene(at=at)
    keys = list(g.pieces.keys())
    for o, (node, slot) in zip(made, keys):
        o.name = '%s_%s__%s' % (kind, node, look(g.slots[slot]))
        grp = node.split('-')[0] if '-' in node else None
        if opened and grp:
            gi = info['groups'].get(grp, {})
            hx, hy, hz = gi.get('hinge', [0, 0, 0])
            hb = gunkit.P(hx, hy, hz)
            if grp == 'Zip':
                M = Matrix.Translation(Vector((info.get('run', 2.4) * opened, 0, 0)))
            elif info['open'] == 'pop':
                M = Matrix.Translation(Vector((0.5, 0, 1.6)) * opened) @ Matrix.Translation(hb) @ Matrix.Rotation(-0.9 * opened, 4, 'Y') @ Matrix.Translation(-hb)
            else:
                # (game: Angles(+a) about x in the Roblox frame = about Blender's x as well, with z-back -> -y)
                M = Matrix.Translation(hb) @ Matrix.Rotation(math.radians(gi.get('angle', 100)) * opened, 4, 'X') @ Matrix.Translation(-hb)
            o.matrix_world = at @ M
    return made, info, g


def export_all(out_dir, only=None):
    import rbxglb
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs, infos = [], {}
    for kind in BUILD:
        if only and kind not in only: continue
        made, info, g = to_scene(kind)
        lo, hi = g.bounds()
        info['lo'], info['hi'], info['tris'], info['pieces'] = lo, hi, g.tris(), len(g.pieces)
        infos[kind] = info
        objs += made
    rbxglb.turn_for_roblox(objs)
    path = os.path.join(out_dir, 'loot_upload.glb')
    size = rbxglb.export_glb(path)
    json.dump(infos, open(os.path.join(out_dir, 'loot.json'), 'w'), indent=1)
    return path, size, infos


# ------------------------------------------------------------------------------------------------- previews
def preview(out_dir):
    W_, H_ = 1600, 900
    def reset():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 28; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = W_, H_
        sc.view_settings.view_transform = 'Standard'
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.64, 0.68, 1)
        w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
        d = bpy.data.lights.new('sun', 'SUN'); d.energy = 3.2; d.angle = 0.25
        o = bpy.data.objects.new('sun', d); o.rotation_euler = Euler((math.radians(48), 0, math.radians(-35))); sc.collection.objects.link(o)
        # a floor
        bpy.ops.mesh.primitive_plane_add(size=60)
        fl = bpy.context.active_object
        m = bpy.data.materials.new('floor'); m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.33, 0.35, 1)
        m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
        fl.data.materials.append(m)
        return sc
    def camera(sc, loc, look, fov=32):
        cd = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cd); sc.collection.objects.link(o)
        o.location = loc
        f = (Vector(look) - Vector(loc)).normalized()
        r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
        o.rotation_euler = Matrix((r, u, -f)).transposed().to_euler()
        cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(fov); cd.clip_end = 200
        sc.camera = o
    def shot(name, opened):
        sc = reset()
        xs = {'bag': -4.6, 'crate': 0.0, 'spray': 4.0}
        for kind, x in xs.items():
            # (each faces the camera a little turned: front = Roblox -z = Blender +y)
            at = Matrix.Translation(Vector((x, 0, 0))) @ Matrix.Rotation(math.radians(200), 4, 'Z')
            to_scene(kind, at=at, opened=opened)
        camera(sc, (1.2, -15.5, 6.2), (0, 0, 1.25), fov=30)
        sc.render.filepath = os.path.join(out_dir, name)
        bpy.ops.render.render(write_still=True)
        print('RENDER', sc.render.filepath)
    shot('loot_shut.png', 0.0)
    shot('loot_open.png', 1.0)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0]
    os.makedirs(out_dir, exist_ok=True)
    if '--preview' in argv:
        preview(out_dir)
    only = [a.split('=', 1)[1] for a in argv if a.startswith('--only=')]
    path, size, infos = export_all(out_dir, only=only[0].split(',') if only else None)
    for k, v in infos.items():
        print('LOOT', k, v['tris'], 'tris', v['pieces'], 'pieces', 'lo', v['lo'], 'hi', v['hi'], 'groups', json.dumps(v['groups']))
    print('WROTE', path, size, 'bytes')
