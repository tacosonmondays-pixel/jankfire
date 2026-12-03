# The hotel lobby's sofa and armchair, fused (3 Dec 2026). The owner, on the Grand lobby photo: "can they be one piece? it
# looks ugly when you can tell they're like 3 different pieces, and they're not even aligned correctly". The old
# hotel_models.seat() stacked four soft boxes (a tan base, green arms, the cushions, a sunk plinth of feet), each rounded on
# its own, so the seams showed as gaps and steps.
# Here the upholstery is ONE closed shell: the base, both arms and the back joined by a boolean union and bevelled as one
# body, so its edges flow round the corners. The cushions sit in its well with real seams between them; four short wooden
# feet hold it 0.3 off the floor. Same footprint and pivot as before (HubHotel places them with K.put): 7.4 x 3.3 and
# 3.6 x 3.3, the pivot on the floor at the footprint's middle, the front toward Roblox +Z (structkit: -Y).
#   ht_sofa       7.4 x 3.3 x 3.05: three seat cushions, three back cushions
#   ht_armchair   3.6 x 3.3 x 3.05: one of each
# The seat cushions' top is SEAT_TOP (1.55; the old cushion's top was 1.6), where K.seatsOn's rays land.
# run: blender -b --factory-startup -P tools/roblox/hotel_seats.py -- <out_dir> [--take=b]
#   take b (default, the critic's pick): the cushions one shade lighter; take a: the cushions in the shell's green
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from structkit import *
from chunky import _emit

ACC, ACC2, WOOD2 = '4d6a58', '5d7a67', '5b4434'         # (hotel_models: the hotel's one accent, its lighter shade, dark wood)
D_, FOOT, BASE_TOP, SEAT_TOP, ARM_TOP, BACK_TOP = 3.3, 0.42, 1.0, 1.55, 2.2, 3.05
ARM_W, BACK_D = 0.85, 1.0             # (critic r1: chunkier arms and back rail, rounder edges, sturdier feet)
RX = lambda a: Matrix.Rotation(a, 4, 'X')
TAKE = ([a.split('=', 1)[1] for a in sys.argv if a.startswith('--take=')] or ['b'])[0]   # (critic r1: B 7/10 over A 6.5)
CUSH = ACC if TAKE == 'a' else ACC2

def _box_obj(x0, y0, z0, x1, y1, z1):
    me = bpy.data.meshes.new('h')
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('h', me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def fused(kind, hexc, block, cuts, bevel, segs=3, angle=30):
    """ONE closed body carved from one block: the cut boxes taken away by an exact boolean (they overshoot the block,
    so no face of a cut lies on a face of the block: a union of boxes sharing their outer faces left slivers that
    showed as dark dents at the corners, critic r2), then one bevel over the whole body (the inside corners get a
    fillet too), handed to the kit as a single piece"""
    obs = [_box_obj(*block)] + [_box_obj(*b) for b in cuts]
    main = obs[0]
    for o in obs[1:]:
        m = main.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = o
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(main.evaluated_get(dg))
    for o in obs: bpy.data.objects.remove(o, do_unlink=True)
    # (the boolean leaves its flat faces cut into slivers; a bevel over those chews the corners. Merge every flat face
    # back into one polygon first, then bevel the clean body)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(ob)
    bv = ob.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = segs; bv.limit_method = 'ANGLE'
    bv.angle_limit = math.radians(angle); bv.profile = 0.5; bv.miter_outer = 'MITER_ARC'; bv.use_clamp_overlap = True
    tr = ob.modifiers.new('t', 'TRIANGULATE')
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(me2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(me); bpy.data.meshes.remove(me2)
    _emit(kind + '_' + hexc, bm, I4)

def seat(L, n):
    hw, hd = L / 2, D_ / 2
    # the shell: one block up to the back's top, the seat's well and the space over the arms (in front of the back)
    # cut away: base, arms and back are one body
    yb, big = hd - BACK_D, 2.0
    fused('fabric', ACC, (-hw, -hd, FOOT, hw, hd, BACK_TOP),
          [(-hw + ARM_W, -hd - big, BASE_TOP, hw - ARM_W, yb, BACK_TOP + big),       # the well
           (-hw - big, -hd - big, ARM_TOP, hw + big, yb, BACK_TOP + big)],         # over the arms
          bevel=0.26, segs=4)
    # (critic r3, 8/10: ship. A panel let into the back was tried for the plain rear and dropped: the bevel's overlap
    # clamp shrank every rounded edge of the shell to the panel's shallow depth)
    # the cushions in its well: n across, seams between them (a 0.06 gap), 0.03 off the arms
    gap, side = 0.06, 0.03
    x0, x1 = -hw + ARM_W + side, hw - ARM_W - side
    w = (x1 - x0 - gap * (n - 1)) / n
    yb = hd - BACK_D                                                  # the back's face
    for i in range(n):
        cx = x0 + w / 2 + i * (w + gap)
        th = SEAT_TOP - BASE_TOP + 0.08                               # (sunk 0.08 into the shell's base: no gap under it)
        soft('fabric', CUSH, w, (yb - 0.1) - (-hd + 0.02), th, cx, ((yb - 0.1) + (-hd + 0.02)) / 2, BASE_TOP - 0.08 + th / 2, 0.22, segs=3, small=0.0)
        # the back cushion, 0.5 thick, leaning 10 degrees back: its foot on the seat cushion (1.5), its top-back edge
        # 0.03 in front of the back rail and 0.35 under the rail's top, so it never shows over the rail's rounded edge
        # (critic r2: from behind, the old cushions' tops poked through the rail as bumps)
        a, t = math.radians(10), 0.5
        z_foot, z_top = SEAT_TOP - 0.05, BACK_TOP - 0.35
        bh = (z_top - z_foot + t * math.sin(a)) / math.cos(a)
        zc = z_foot + bh / 2 * math.cos(a) - t / 2 * math.sin(a)
        yc = yb - 0.03 - (t / 2 * math.cos(a) + bh / 2 * math.sin(a))
        soft('fabric', CUSH, w, t, bh, 0, 0, 0, 0.22, segs=3, small=0.0, M=T(cx, yc, zc) @ RX(-a))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cy('wood', WOOD2, 0.16, FOOT + 0.08, sx * (hw - 0.5), sy * (hd - 0.5), (FOOT + 0.08) / 2, segs=12, bevel=0.04, r2=0.21)   # (tapering to the floor)

if __name__ == '__main__':       # (run on its own: the two seats as their own kit, for a swap. hotel_models imports seat())
    reset()
    seat(7.4, 3); keep('ht_sofa')
    seat(3.6, 1); keep('ht_armchair')
    export_all('ht_seats.glb')
