# The hub playground's 32 x 16, 32 x 32 and 32 x 48 pylons (TowerC, under its landing) drawn at size (3 Dec 2026, the owner's no-squash
# rule): playground_props.py's shaft and collar builders at 32 x 48, so StructurePass never stretches the 16 or 32 ones
# across it. pg_shaftT: one extruded section 16 long (stretched up only, which changes nothing but its length);
# pg_collarT: its band, k = sqrt(48 / 16) as the playground sizes collars. Same frame as playground_props (z up, front -Y).
#   run: blender -b --factory-startup -P tools/roblox/playground_tower.py -- <out_dir>   (playground_tower.glb)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structkit import *
import playground_props as P

reset()
# (the 32 x 16 and 32 x 32 ones too: playground_props.py builds them only when run alone, so the playground kit's asset,
# made by playground_models.py, has none)
for name, w, d in (('L', 32.0, 16.0), ('B', 32.0, 32.0), ('T', 32.0, 48.0)):
    P.shaft(w, d); keep('pg_shaft' + name)
    P.collar(w, d); keep('pg_collar' + name)
export_all('playground_tower.glb')
