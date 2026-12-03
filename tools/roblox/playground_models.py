# THE PLAYGROUND KIT (structure pass, 15 Nov 2026): the secret movement course gets a design of its own. it was a set of
# gridded test blocks on a bright sky; it becomes a floodlit yard at dusk: concrete pylons, decks with a lit amber edge,
# grapple pods hung on cables from light masts. every piece is made to FIT one of the course's blocks (the block stays
# the collision, so pads, hooks and jumps are what they were). chunky style, the serious pass's palette.
# 1 unit = 1 stud, Z up. decks, the stone and the pod are centred on their block's middle (z -8..8); the rest stand on z 0.
#   pg_shaft      one 16 x 16 x 16 length of pylon (stretched in Studio to a block's height, and to 32 wide)
#   pg_collar     the band round a pylon, 17.6 x 17.6 x 2.4
#   pg_footing    a pylon's foot, 22 x 22 x 6
#   pg_deckA..G   a deck 16 thick: A 64x64, B 64x48, C 48x48, D 48x32, E 64x32, F 64x16, G 32x48
#   pg_stone      a stepping stone, 16 x 16 x 16
#   pg_pod        a grapple pod, 16 x 16 x 16, with its cable clamp on top (to z 10.4)
#   pg_masthead   the lamp head on a light mast, 18.6 x 18.6 x 25 (stands on the mast's top)
#   pg_chevron    a painted arrow for a deck, 9 x 7 x 0.12, pointing -Y
#   pg_gantry     a sign gantry, 26 x 2.4 x 15: two posts and a lit beam (the sign hangs in it)
# run: blender -b --factory-startup -P tools/roblox/playground_models.py -- <out_dir> [preview.jpg]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structkit import *
from structkit import _emit
import playground_props     # (3 Dec 2026, the prop audit: pg_shaft, pg_pod, pg_gantry are playground_props.py's one-piece models)

CONC, PALE, MIDC, RIB, GRAPH, DARK = '8b8d93', 'a9abaf', '7d8088', '6a6e77', '4d515a', '34363d'
TOP, AMBERGLOW, AMBER, WARM = '5c6068', 'f0c468', 'd6a738', 'f2dcc0'
reset()

# ------------------------------------------------------------------ pg_shaft (playground_props: one extruded section)
playground_props.shaft(); keep('pg_shaft')

# ------------------------------------------------------------------ pg_collar / pg_footing (playground_props: drawn at size; one sloped plinth)
playground_props.collar(); keep('pg_collar')
playground_props.footing(); keep('pg_footing')

# ------------------------------------------------------------------ decks and the stone (playground_props, prop audit batch 3: one concrete body,
# a pale walking inlay, a lit slot let into each side; the stone a small deck on a shallow toe-kick)
for name, (w, d) in (('A', (64, 64)), ('B', (64, 48)), ('C', (48, 48)), ('D', (48, 32)), ('E', (64, 32)), ('F', (64, 16)), ('G', (32, 48))):
    playground_props.deck(w, d)
    keep('pg_deck' + name)
playground_props.stone(); keep('pg_stone')

# ------------------------------------------------------------------ pg_pod (playground_props: the band let in, portholes recessed)
playground_props.pod(); keep('pg_pod')

# ------------------------------------------------------------------ pg_masthead, pg_chevron (playground_props: one housing with recessed lamps and
# a thick mast; the arrow one flat body)
playground_props.masthead(); keep('pg_masthead')
playground_props.chevron(); keep('pg_chevron')

# ------------------------------------------------------------------ pg_gantry (playground_props: one frame)
playground_props.gantry(); keep('pg_gantry')

export_all('playground.glb')
argv = sys.argv[sys.argv.index('--') + 1:]
if len(argv) > 2: MODELS[:] = [m for m in MODELS if m[0] in argv[2].split(',')]
if len(argv) > 1: preview(argv[1], cols=6, gap=8.0)
