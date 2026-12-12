# THE OPTIC MOUNTS (12 Dec 2026, owner-approved via guns-remodel): the swappable sights' second half. One kit model per
# gun, w_mount_<gun>, built in that gun's own frame (its origin and axes, so it attaches at identity), the MIX look
# (the optics' dark matte body, steel bolts), no text. Each carries a Picatinny rail (21.2 mm top, scaled with the
# optics on that gun) the optics clamp to, and the gun-specific part that holds it the way the real gun's mounts do:
#   - smg (MP5): a claw mount: a saddle hugging the receiver's round top, four claws gripping its sides (the rear pair
#     hooked into the side flute), hex bolts on the right;
#   - ar (AK): a side mount: a clamp on the receiver's left side (a throw lever with a thumb paddle), an arm rising
#     clear of the dust cover and over it to a rail above the bore line (a 4.6-7 mm air gap: the cover still lifts off);
#   - shotgun (870): a saddle rail: a base hugging the receiver's crown, side plates down the receiver bolted through
#     the trigger-group pins;
#   - burst (Vector): a low riser: a clamp body on the gun's own top rail lifting a new rail to lower-third co-witness;
#   - lmg (M249): a rail on the feed cover on a 4 mm base following its dome, from the hinge to the rear sight's saddle,
#     steel screws between slots (it rides the cover node: the cover opens with it on; the rear ring stays, under the
#     aimed view);
#   - autoshot (AA-12): a rail along the carry handle's top;
#   - pistol (1911): no mount: the mini dot sits in the slide's optic cut (gun_1911.py: a full-width pocket between the
#     port and the rear sight, filled by a cover plate, slide_wzA__plate, hidden with the dot on), riding the slide.
# Each mount's notes (meta) carry: gun, seats {optic: {at, scale}} (where that optic's origin goes, in the gun's frame,
# and the uniform scale to draw it at: the optics are real size, the guns 1.15-1.45 x), carrier (the node the optic and
# mount ride), hide (the iron pieces to hide with an optic on), hat {optic: {at, room}} (where a hat stands with that
# optic on: its flat top). Seat heights: lower-third co-witness over the irons where the gun allows (AK, Vector); where
# the irons sit too low over the receiver for that (MP5, 870, M249, AA-12, pistol) the optic sits as low as a real
# mount puts it. PIECES: mount_wzN__body (2c2f34), mount_wzN__trim (43474e steel). Kind 'mount'.
#   blender -b --factory-startup -P tools/roblox/gun_mounts.py -- <out_dir> [smg ar shotgun burst lmg autoshot]
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curvekit as K
from curvekit import add
from gun_m4test import hs
from gun_laser import rect
from gun_cart import tube
import gun_optics as O
from gun_optics import KitPart, cyl

OPTIC = {'reddot': O.reddot, 'holo': O.holo, 'minidot': O.minidot}
_OPT = {}


def optic_notes(key):
    if key not in _OPT:
        g = OPTIC[key](); _OPT[key] = (dict(g.spots), dict(g.extra))
    return _OPT[key]


def paint(g):
    g.slot('body', '2c2f34', 'p'); g.rough['body'] = 0.6
    g.slot('trim', '43474e', 'm'); g.rough['trim'] = 0.4


def rail(g, z0, z1, top, s, x=0.0, slots=True):
    """a Picatinny rail scaled by s: a 21.2 mm (x s) top, 45-degree flanks under it (where the optics' jaws grip), an
       undercut, its foot; cross slots every 10 mm (x s) cut 3 mm deep; z0 .. z1 along the gun"""
    P = [(-0.0095, -0.0065), (0.0095, -0.0065), (0.0095, -0.0055), (0.0078, -0.0047), (0.0078, -0.004), (0.0106, -0.0013),
         (0.0106, -0.0004), (0.0102, 0.0), (-0.0102, 0.0), (-0.0106, -0.0004), (-0.0106, -0.0013), (-0.0078, -0.004),
         (-0.0078, -0.0047), (-0.0095, -0.0055)]
    bar = K.slab([(x + a * s, top + b * s, 0.0) for a, b in P], 'xy', z0, z1)
    cuts = []
    if slots:
        pitch, w = 0.01 * s, 0.0053 * s
        n = int((z1 - z0 - 0.006 * s) // pitch)
        za = (z0 + z1) / 2 - (n - 1) * pitch / 2
        g.rail_slots = [za + k * pitch for k in range(n)]   # (not g.slots: the paint slots live there)
        for k in range(n):
            zc = za + k * pitch
            cuts.append(K.slab(rect(zc - w / 2, zc + w / 2, top - 0.003 * s, top + 0.01, 0.0), 'zy', x - 0.02 * s, x + 0.02 * s))
    add(g, 'mount_wzN__body', hs([bar], through=cuts, bevel=0.0005, segs=1))   # (slots crisp: a bevel on 30+ cuts costs 1,000 tris)
    return top - 0.0065 * s                     # (its foot)


def hexbolt(g, x0, x1, y, z, r=0.0034):
    add(g, 'mount_wzN__trim', hs([tube([(x0, y, z), (x1, y, z)], r, (0.0, 1.0, 0.0), k=6)], bevel=0.0005, cb=0.0))


def finish(g, key, seats, carrier, hide, notes=''):
    """the mount's notes: seats {optic: (at, scale)}, carrier, hide; the hat over each optic"""
    sd, hat = {}, {}
    for o, (at, s) in seats.items():
        sd[o] = {'at': [round(c, 4) for c in at], 'scale': s}
        sp, ex = optic_notes(o)
        h = sp['hat']
        hat[o] = {'at': [round(at[i] + s * h[i], 4) for i in range(3)], 'room': [round(s * c, 4) for c in ex['hatRoom']]}
        g.spots['seat_' + o] = tuple(sd[o]['at'])
    g.extra.update({'gun': key, 'seats': sd, 'carrier': carrier, 'hide': hide, 'hat': hat})
    if notes: g.extra['notes'] = notes
    return g


# ================================================================================================ smg: the MP5 claw mount
def smg():
    s, top = 1.2, 0.0545                        # the optics' scale here, the rail's top (the iron line's height)
    RW, RT = 0.0218, 0.0425; RC = RT - RW       # the receiver's half width, top, the centre of its round top
    g = KitPart('w_mount_smg', 'mount'); paint(g)
    foot = rail(g, -0.065, 0.08, top, s)
    # the saddle: hugging the round top (its inside the receiver's arc, 0.5 mm in), walls 3.7 mm down each side
    out = K.slab([(-0.0255, RC + 0.002, 0.0), (0.0255, RC + 0.002, 0.0), (0.0255, RC + 0.012, 0.006), (0.0125, foot + 0.0004, 0.003),
                  (-0.0125, foot + 0.0004, 0.003), (-0.0255, RC + 0.012, 0.006)], 'xy', -0.07, 0.085)
    arc = [(0.0, -0.05)] + [((RW - 0.0005) * math.cos(math.pi * i / 24), RC + (RW - 0.0005) * math.sin(math.pi * i / 24)) for i in range(25)]
    arc = [(RW - 0.0005, -0.05)] + arc[1:] + [(-RW + 0.0005, -0.05)]
    cut = K.slab([(a, b, 0.0) for a, b in arc], 'xy', -0.1, 0.12)
    add(g, 'mount_wzN__body', hs([out], cuts=[cut], bevel=0.0012, cb=0.0005))
    # the claws: a pair each side, front and back, down to the flute; the hooks reach into it; bolts on the right
    for z0, z1 in ((-0.068, -0.047), (0.062, 0.083)):
        for sx in (-1, 1):
            leg = K.slab(rect(z0, z1, RC - 0.0095, RC + 0.008, 0.0015), 'zy', *sorted((sx * (RW - 0.0005), sx * (RW + 0.0042))))
            hook = K.slab(rect(z0 + 0.002, z1 - 0.002, RC - 0.0095, RC - 0.0055, 0.0), 'zy', *sorted((sx * (RW - 0.0036), sx * (RW + 0.001))))
            add(g, 'mount_wzN__body', hs([leg, hook], bevel=0.0009, cb=0.0))
        hexbolt(g, RW + 0.0038, RW + 0.0068, RC - 0.002, (z0 + z1) / 2)
        add(g, 'mount_wzN__trim', cyl((-RW - 0.0062, RC - 0.002, (z0 + z1) / 2), (-RW - 0.0038, RC - 0.002, (z0 + z1) / 2), 0.0024, k=10))
    return finish(g, 'smg', {'reddot': ((0.0, top, 0.03), s), 'holo': ((0.0, top, 0.03), s)}, 'body',
                  ['sight_wzN__metal', 'fsight_wzN__metal'])


# ================================================================================================ ar: the AK side mount
def ar():
    s, top = 1.35, 0.086                        # the rail over the dust cover: the axis at lower-third co-witness
    RW = 0.0245                                 # the receiver's half width
    g = KitPart('w_mount_ar', 'mount'); paint(g)
    foot = rail(g, -0.12, 0.04, top, s)
    pt = foot + 0.0004                          # (the plate's top, the rail's foot in it)
    pb = pt - 0.004                             # (the plate's underside: 4.6 mm over the cover's rib, 7 mm over its crown)
    plate = K.slab([(-0.0135, pb, 0.0), (0.0135, pb, 0.0), (0.0135, pt, 0.0015), (-0.0135, pt, 0.0015)], 'xy', -0.12, 0.04)
    # the clamp on the receiver's left side and the arm rising clear of the dust cover, over it to the plate
    arm = K.slab([(-0.0365, -0.004, 0.002), (-0.024, -0.004, 0.0), (-0.024, 0.026, 0.0), (-0.0305, 0.031, 0.003), (-0.0305, 0.052, 0.006),
                  (-0.0155, pb, 0.004), (0.0, pb, 0.0), (0.0, pt, 0.0), (-0.0195, pt, 0.006), (-0.0365, 0.056, 0.008)],
                 'xy', -0.11, -0.03)
    add(g, 'mount_wzN__body', hs([plate, arm], bevel=0.0012, cb=0.0))
    # the throw lever: a pivot boss at the front, the arm 45 mm back along the clamp standing 4 mm proud of it, a thumb
    # paddle at its free end; the clamp's two bolt heads above it
    add(g, 'mount_wzN__trim', cyl((-0.041, 0.012, -0.098), (-0.0358, 0.012, -0.098), 0.0055, k=14))
    arm_ = K.slab(rect(-0.1, -0.058, 0.009, 0.015, 0.0025), 'zy', -0.0405, -0.0375)
    pad = K.slab([(-0.061, 0.0045, 0.0), (-0.047, 0.0035, 0.0), (-0.045, 0.0195, 0.0), (-0.059, 0.0195, 0.0)], 'zy', -0.0425, -0.0375)
    add(g, 'mount_wzN__trim', hs([arm_, pad], bevel=0.0009, cb=0.0))
    add(g, 'mount_wzN__trim', cyl((-0.0425, 0.012, -0.098), (-0.0395, 0.012, -0.098), 0.0028, k=6))   # (its pivot screw)
    for z in (-0.095, -0.045):
        add(g, 'mount_wzN__trim', cyl((-0.0378, 0.033, z), (-0.0355, 0.033, z), 0.0026, k=10))
    return finish(g, 'ar', {'reddot': ((0.0, top, -0.03), s), 'holo': ((0.0, top, -0.03), s)}, 'body',
                  ['sight_wzN__metal', 'fsight_wzN__metal'])


# ================================================================================================ shotgun: the 870 saddle rail
def shotgun():
    s = 1.15
    RW, RT = 0.0255, 0.0602                     # the receiver's half width and top
    top = RT + 0.0028 + 0.0065 * s              # the rail's top: on a 2.8 mm base over the crown
    g = KitPart('w_mount_shotgun', 'mount'); paint(g)
    foot = rail(g, -0.19, 0.02, top, s)
    out = K.slab([(-0.0285, RT - 0.013, 0.0), (0.0285, RT - 0.013, 0.0), (0.0285, RT - 0.004, 0.003), (0.0128, foot + 0.0004, 0.002),
                  (-0.0128, foot + 0.0004, 0.002), (-0.0285, RT - 0.004, 0.003)], 'xy', -0.195, 0.025)
    cut = K.slab([(-RW + 0.0005, -0.1, 0.0), (RW - 0.0005, -0.1, 0.0), (RW - 0.0005, RT - 0.019, 0.0), (RW - 0.0075, RT - 0.0041, 0.0),
                  (0.0, RT - 0.0005, 0.0), (-RW + 0.0075, RT - 0.0041, 0.0), (-RW + 0.0005, RT - 0.019, 0.0)], 'xy', -0.25, 0.08)
    # the side plates down the receiver to the trigger-group pins, bolted through them
    sides = [K.slab(rect(-0.17, -0.03, 0.018, RT - 0.011, 0.004), 'zy', *sorted((sx * (RW - 0.0005), sx * (RW + 0.003)))) for sx in (-1, 1)]
    add(g, 'mount_wzN__body', hs([out] + sides, cuts=[cut], bevel=0.0012, cb=0.0005))
    for z in (-0.15, -0.05):
        hexbolt(g, RW + 0.0026, RW + 0.0056, 0.027, z)
        add(g, 'mount_wzN__trim', cyl((-RW - 0.0052, 0.027, z), (-RW - 0.0026, 0.027, z), 0.0025, k=10))
    return finish(g, 'shotgun', {'reddot': ((0.0, round(top, 4), -0.06), s), 'holo': ((0.0, round(top, 4), -0.065), s)}, 'body',
                  ['sight_wzN__metal', 'fsight_wzN__plate', 'fsight_wzN__insert'])


# ================================================================================================ burst: the Vector riser
def burst():
    s, top = 1.35, 0.118                        # lifts the optics to lower-third co-witness over the flip-ups' line
    VT = 0.106                                  # the Vector's own rail's top (its sides 0.025, chamfered to 0.021)
    g = KitPart('w_mount_burst', 'mount'); paint(g)
    foot = rail(g, -0.04, 0.078, top, s)      # (the riser stops 8 mm before the rear flip-up's base at z 0.09)
    body = K.slab([(-0.0285, 0.0945, 0.0), (0.0285, 0.0945, 0.0), (0.0285, foot + 0.0004, 0.002), (-0.0285, foot + 0.0004, 0.002)],
                  'xy', -0.045, 0.082)
    cut = K.slab([(-0.0245, 0.07, 0.0), (0.0245, 0.07, 0.0), (0.0245, VT - 0.0055, 0.0), (0.0205, VT - 0.0005, 0.0),
                  (-0.0205, VT - 0.0005, 0.0), (-0.0245, VT - 0.0055, 0.0)], 'xy', -0.06, 0.13)
    add(g, 'mount_wzN__body', hs([body], cuts=[cut], bevel=0.0012, cb=0.0005))
    hexbolt(g, 0.0282, 0.0322, 0.0995, 0.02, r=0.0042)
    add(g, 'mount_wzN__trim', cyl((-0.0312, 0.0995, 0.02), (-0.0282, 0.0995, 0.02), 0.003, k=10))
    return finish(g, 'burst', {'reddot': ((0.0, top, 0.02), s), 'holo': ((0.0, top, 0.02), s)}, 'rail',
                  ['sight_wzN__dark', 'fsight_wzN__dark'])


# ================================================================================================ lmg: the M249 feed-cover rail
def lmg():
    s, CT = 1.35, 0.0924                        # the feed cover's top (its crown; 1.5 mm lower at x 0.016)
    top = CT + 0.004 + 0.0065 * s              # (on a 4 mm base)
    g = KitPart('w_mount_lmg', 'mount'); paint(g)
    foot = rail(g, -0.145, 0.044, top, s)     # (from the hinge to the rear sight's saddle at z 0.05: 78 % of the cover)
    # the base: its underside following the cover's dome (0.5 mm into it), its sides chamfered
    base = K.slab([(-0.019, CT - 0.0033, 0.0), (-0.01, CT - 0.0011, 0.0), (0.0, CT - 0.0005, 0.0), (0.01, CT - 0.0011, 0.0),
                   (0.019, CT - 0.0033, 0.0), (0.019, foot - 0.0015, 0.0), (0.0165, foot + 0.0004, 0.0), (-0.0165, foot + 0.0004, 0.0),
                   (-0.019, foot - 0.0015, 0.0)], 'xy', -0.149, 0.048)
    add(g, 'mount_wzN__body', hs([base], bevel=0.001, cb=0.0))
    # (steel screw heads on the rail's top between slots, clear of where the optics' clamps sit: z -0.08 .. 0.015)
    gaps = [(a + b) / 2 for a, b in zip(g.rail_slots, g.rail_slots[1:]) if not -0.085 < (a + b) / 2 < 0.02]
    for z in (gaps[0], gaps[2], gaps[-1]):
        add(g, 'mount_wzN__trim', cyl((0.0, top - 0.0004, z), (0.0, top + 0.0012, z), 0.0022, k=10, up=(0.0, 0.0, 1.0)))
    return finish(g, 'lmg', {'reddot': ((0.0, round(top, 4), -0.035), s), 'holo': ((0.0, round(top, 4), -0.03), s)}, 'cover',
                  ['sight_wzN__dark'],
                  'the rail is the feed cover\'s: mount and optic ride node cover (it opens on reload with them on)')


# ================================================================================================ autoshot: the AA-12 handle rail
def autoshot():
    s, HT = 1.25, 0.07                          # the carry handle's top
    top = HT - 0.0005 + 0.0065 * s
    g = KitPart('w_mount_autoshot', 'mount'); paint(g)
    foot = rail(g, -0.24, 0.1, top, s)
    for z in (-0.225, -0.07, 0.085):              # (its screws, either side)
        for sx in (-1, 1):
            add(g, 'mount_wzN__trim', cyl((sx * 0.0128, HT - 0.0004, z), (sx * 0.0128, HT + 0.0012, z), 0.0016, k=8))
    return finish(g, 'autoshot', {'reddot': ((0.0, round(top, 4), 0.045), s), 'holo': ((0.0, round(top, 4), 0.05), s)}, 'deck',
                  ['sight_wzN__dark'])


# ================================================================================================ pistol: no mount, the seat
PISTOL = {'gun': 'pistol', 'seats': {'minidot': {'at': [0.0, 0.0412, -0.001], 'scale': 1.4}}, 'carrier': 'slide',
          'hide': ['slide_wzN__rsight', 'slide_wzN__fsight', 'slide_wzN__dot', 'slide_wzN__rdot', 'slide_wzA__plate']}

BUILD = {'smg': smg, 'ar': ar, 'shotgun': shotgun, 'burst': burst, 'lmg': lmg, 'autoshot': autoshot}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    os.makedirs(out_dir, exist_ok=True)
    for key in argv[1:] or list(BUILD):
        g = BUILD[key]()
        path, lo, hi, tris, n = g.export(out_dir)
        print('NOTES', key, json.dumps({k: g.extra[k] for k in ('seats', 'carrier', 'hide', 'hat')}))
        print('BUILT', key, tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
