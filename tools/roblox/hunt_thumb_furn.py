# HOUSE HUNT thumbnail furniture (4 Dec 2026): one piece of THE HOUSE's furniture (hunt_house_props2's own draw functions) at the origin, exported alone
#   blender -b --factory-startup -P tools/roblox/hunt_thumb_furn.py -- <out dir> <kind>   (sofa3, armchair, coffee, ...)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import arenakit as K
import hunt_house_props2 as P2
OUT, KIND = K.ARGS[0], K.ARGS[1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
ok = P2.draw2(KIND, 0, 0, 0, 0)
print('DRAWN', KIND, ok)
K.finish('furn_' + KIND, OUT, None, (), prefix='furn_' + KIND)
