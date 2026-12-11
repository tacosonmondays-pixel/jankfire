# THE HAT TRICK WITH NO PRIMITIVES (owner, 11 Dec 2026: "Try making a weapon with no primitives"). The burst rifle,
# the most box-built gun in the live set (gun_set.py PICK 'burst' = look B: a slab body, a box carry handle, a box grip,
# a stacked-box magazine, a plain tube barrel), drawn again from a real gun: the FN F2000 (a bullpup like the Hat Trick,
# with the same layout: the hand loop in front, the magazine behind the grip, a cover on top). Nothing starts from a
# cube or a cylinder: every part is an outline drawn as curves over the reference photo, pushed out and rounded
# (tools/roblox/curvekit.py); the barrel is lathed from a drawn half-profile; the sights are front-view outlines; the
# details (the three blue squares, the stock's dark panel, the charging slot) are pockets cut from edge loops.
#
# The reference: "FN F2000.png" by ZiaLater, Wikimedia Commons, CC BY-SA 4.0 (a museum piece, Grand Curtius, Liege),
# read off a screen view at 800 px across (u right, v down; the picture's own top-left is (0, 0) after the letterbox).
# The F2000 is not the Rivals burst rifle and not our Classic Burst (a FAMAS type).
#
# Kept from the live Hat Trick: its palette (the blue, the deck grey, the dark), its signature (three blue squares on
# the top, the three-round burst), the sight line (y 0.1448: the same aim height), the grip where the hand is, and the
# moving nodes the game uses (mag, charge). Moved: the muzzle (the real gun's short barrel), the rear sight (onto the
# cover's back ear) and so the ADS eye distance; holds.json's burst row would need its aimZ looked at if this goes live.
#   blender -b --factory-startup -P tools/roblox/gun_noprim.py -- <out_dir>        -> <out_dir>/w_burst.glb
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gunkit
from gunkit import Gun
from gun_models import FRAME, DARK, BLACK, DECK, STEEL
import curvekit as K


class NPGun(Gun):
    def to_scene(self, *a, **kw):
        objs = super().to_scene(*a, **kw)
        K.weighted(objs)
        return objs


# the reference's pixels -> the frame: 1.5 mm a pixel; the grip's palm (u 505, v 215) on the live hold's grip
R = K.Ref(k=0.0015, u0=505, z0=-0.105, v0=215, y0=-0.135)
AIM = 0.1448            # the live Hat Trick's aim line (Weapons spots.sight y)
BW = 0.074              # the body's width
BY = R.zy(0, 122.5)[1]  # the barrel's axis


def burst():
    g = NPGun('w_burst')
    g.slot('deck', DECK); g.slot('body', '44577c'); g.slot('frame', FRAME); g.slot('dark', DARK); g.slot('black', BLACK)
    g.slot('steel', STEEL)
    mz = R.zy(13, 0)[0]
    rs0, rs1 = R.zy(472, 0)[0], R.zy(494, 0)[0]     # the rear sight on the cover's back ear
    fs0, fs1 = R.zy(258, 0)[0], R.zy(282, 0)[0]     # the front sight on the cover's front ear
    g.spots = {'muzzle': (0, round(BY, 4), round(mz, 4)), 'sight': (0, AIM, round((rs0 + rs1) / 2, 4)),
               'port': (0.037, 0.02, -0.52), 'grip': (0, -0.125, -0.11), 'fore': (0, -0.12, -0.41)}

    # THE BODY (the blue): the lower shell from the nose to the butt-pad line, the hump behind the cover, the hand
    # hole's top edge, the forend's long sweep. Its side carries the stock's dark panel and (left) the charging slot
    K.side(g, 'body_wzA__body', R.pts([
        (117, 100, 4), (135, 99), (300, 97), (505, 96, 3), (509, 86, 4), (525, 81), (545, 81), (562, 86), (575, 95),
        (590, 102), (650, 105), (738, 105, 4), (744, 150), (737, 200), (728, 250), (721, 259, 5), (700, 257),
        (650, 249), (600, 243), (587, 241, 3), (581, 233, 3), (570, 232), (513, 233, 0), (508, 222), (510, 197, 3),
        (500, 190, 3),
        (480, 184), (450, 183), (432, 185, 3), (422, 197), (410, 209), (397, 215), (380, 214), (300, 217), (260, 215),
        (230, 212), (205, 204), (180, 194), (160, 188), (140, 183), (127, 179, 3), (124, 168), (119, 157),
        (114, 148, 3)]),
        w=BW, r=0.007, ri=0.015, seg=4, floor_piece='stock_wzN__dark', pockets=[
            dict(anchors=R.pts([(602, 195, 5), (720, 198, 5), (716, 240, 5), (604, 232, 5)]), depth=0.0045, rim=0.002),
            dict(anchors=R.pts([(250, 126, 2), (410, 126, 2), (410, 134, 2), (250, 134, 2)]), depth=0.005, rim=0.0012,
                 side=-1, piece='body_wzN__dark')])

    # THE COVER (deck grey, the old carry handle's colour): the long sloped top over the barrel, rolled over at the
    # top by a wide oval round (ri), sunk into the body; the three blue squares on each side (the Hat Trick's
    # signature: its three-round burst)
    squares = [dict(anchors=R.pts([(u, 54, 3), (u + 18, 54, 3), (u + 18, 72, 3), (u, 72, 3)]), depth=0.004, rim=0.0015)
               for u in (399, 421, 443)]
    K.side(g, 'cover_wzA__deck', R.pts([
        (128, 112, 4), (129, 101), (138, 94), (148, 88), (162, 83), (179, 79), (193, 72), (206, 61), (223, 48), (241, 39), (256, 34),
        (300, 34), (400, 36), (470, 38), (488, 38), (497, 43), (503, 60), (508, 78), (511, 90), (512, 112, 4)]),
        w=0.066, r=0.013, ri=0.02, seg=4, pockets=squares, floor_piece='cover_wzN__body')

    # THE CHEEK (deck grey): the stock's top as its own band, from under the cover's back to the butt pad, a little
    # wider than the body, so the top the first-person view looks down (the hump behind the cover) is a layered shell
    # with a step line along it, not one plain blue mass (critic B), and the live Hat Trick's grey top runs on back
    K.side(g, 'cheek_wzA__deck', R.pts([
        (498, 124, 0), (498, 95, 0), (509, 85, 4), (525, 80), (545, 80), (562, 85), (575, 94), (590, 101), (650, 104),
        (731, 104, 4), (733, 129, 4), (690, 132), (640, 130), (590, 126), (545, 122)]),
        w=BW + 0.004, r=0.007, ri=0.012, seg=4)

    # THE HAND LOOP (dark): the band under the finger hole, its front post and the slanted grip at the back
    # (the hole's two ends are rounded walls rising into the body, not the photo's knife-edge tips: a 7 mm round edge
    # cannot live in a wedge that thin)
    K.side(g, 'grip_wzB__dark', R.pts([
        (405, 206, 5), (413, 186), (422, 168, 5), (441, 169, 5), (439, 189), (446, 198), (457, 203), (470, 204),
        (484, 200), (493, 194), (497, 186), (498, 174, 5), (518, 172, 5), (517, 196), (514, 215), (506, 232), (495, 242),
        (489, 246, 5), (475, 250), (455, 251), (440, 249), (426, 244), (414, 236), (404, 226), (396, 216, 5)]),
        w=0.05, r=0.008, ri=0.0095, seg=3)
    # the trigger: a curved blade hanging into the hole
    K.side(g, 'grip_wzB__dark', R.pts([(457, 183, 1), (463, 184), (468, 190), (470, 197, 2), (466, 198, 2), (463, 191),
                                       (458, 187)]), w=0.012, r=0.0015, seg=1)

    # THE MAGAZINE behind the grip (node "mag"), its blue base plate
    K.side(g, 'mag_wzB__dark', R.pts([(489, 226, 0), (490, 270, 4), (542, 279, 4), (549, 275, 3), (576, 228, 0)]),
           w=0.046, r=0.006, ri=0.009, seg=3)
    K.side(g, 'mag_wzN__body', R.pts([(487, 266, 2), (488, 277, 4), (543, 287, 4), (551, 283, 3), (553, 277, 2),
                                      (542, 275), (495, 268)]), w=0.052, r=0.005, seg=2)

    # THE BUTT PAD (dark): the rounded back, slanted to the body
    K.side(g, 'stock_wzB__dark', R.pts([
        (735, 104, 4), (752, 105), (768, 109), (779, 118), (785, 132), (785, 147), (779, 165), (767, 186), (755, 208),
        (745, 230), (735, 253, 5), (719, 259, 4), (726, 228), (733, 195), (738, 150), (734, 112, 4)]),
        w=0.072, r=0.008, ri=0.0085, seg=3)

    # THE BARREL, lathed from its half-profile: the bored flash hider, its waist and collar, the barrel, the gas block
    prof = [(31, 0), (31, 5), (14, 5), (12, 6.5), (12, 13), (14.5, 14.5), (21, 14.5), (23, 9), (38, 9), (41, 13),
            (62, 13), (64, 11), (121, 11), (121, 0)]
    K.turned(g, 'barrel_wzB__dark', [(R.zy(u, 0)[0], rp * R.k) for u, rp in prof], y=BY, sides=16)
    # the barrel's sleeve where it leaves the body: a deep rounded block, narrower than the body (the photo's low tube)
    K.side(g, 'barrel_wzB__dark', R.pts([(66, 112, 6), (122, 112, 0), (122, 147, 0), (70, 147, 6)]), w=0.042, r=0.013,
           ri=0.014, seg=3)

    # THE CHARGING HANDLE on the left (node "charge"): a knob and its stem, in front of its slot
    K.side(g, 'charge_wzB__dark', R.pts([(166, 116, 3), (184, 113, 2), (189, 119), (247, 120, 2), (248, 127, 2),
                                         (189, 128), (184, 132, 2), (166, 130, 3)]),
           w=0.01, x=-(BW / 2 + 0.004), r=0.002, seg=2)

    # THE SIGHTS, drawn from the front: a notch block on the back ear (its floor the aim line), a hood with a pointed
    # post on the front ear (its tip the aim line)
    K.front(g, 'sight_wzN__dark', [(-0.024, 0.127, 0.002), (0.024, 0.127, 0.002), (0.024, 0.153, 0.003),
                                   (0.0055, 0.153, 0.001), (0.0055, AIM + 0.0027), (0.0, AIM), (-0.0055, AIM + 0.0027),
                                   (-0.0055, 0.153, 0.001), (-0.024, 0.153, 0.003)], rs0, rs1, r=0.0015, seg=1)
    K.front(g, 'sight_wzN__dark', [(-0.023, 0.131, 0.002), (0.023, 0.131, 0.002), (0.023, 0.1545, 0.003),
                                   (0.0125, 0.1545, 0.002), (0.0125, 0.139, 0.0015), (0.003, 0.139, 0.001),
                                   (0.003, AIM - 0.0025), (0.0, AIM), (-0.003, AIM - 0.0025), (-0.003, 0.139, 0.001),
                                   (-0.0125, 0.139, 0.0015), (-0.0125, 0.1545, 0.002), (-0.023, 0.1545, 0.003)],
            fs0, fs1, r=0.0012, seg=1)
    return g


BUILD = {'burst': burst}

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else '.'
    os.makedirs(out_dir, exist_ok=True)
    g = burst()
    path, lo, hi, tris, n = g.export(out_dir)
    for (node, slot), bm in sorted(g.pieces.items()):
        print('  PIECE %s__%s %d tris' % (node, slot, sum(len(f.verts) - 2 for f in bm.faces)))
    print('BUILT noprim burst', tris, 'tris', n, 'pieces', 'lo', lo, 'hi', hi, '->', path)
