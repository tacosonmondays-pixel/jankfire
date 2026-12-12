# writes GroveKit.luau's G.DATA block (pieces, sizes, hit boxes) from grove_kit.py's json, and the asset ids if given
# run: py tools/roblox/grove_data.py <grove_quiet.json> [pack=<id>] [quiet=<id>]
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
LUAU = os.path.join(ROOT, 'roblox', 'studio-tools', 'GroveKit.luau')


def v3(a): return 'Vector3.new(%s)' % ', '.join(('%.3f' % x).rstrip('0').rstrip('.') for x in a)


d = json.load(open(sys.argv[1]))
lines = ['G.DATA = {']
for p in d['plants']:
    name = p['name'][2:]
    pieces = ', '.join('{ "%s", "%s", %d }' % (q['name'], q['kind'], q['tris']) for q in p['pieces'])
    hits = ', '.join('{ c = %s, s = %s }' % (v3(h['c']), v3(h['s'])) for h in p['hits'])
    lines.append('\t%s = { cat = "%s", size = %s, pieces = { %s }, hits = { %s } },' % (name, p['cat'], v3(p['size']), pieces, hits))
lines.append('}')
src = open(LUAU, encoding='utf-8').read()
a, b = src.index('-- BEGIN DATA (grove_data.py)\n'), src.index('-- END DATA')
src = src[:a] + '-- BEGIN DATA (grove_data.py)\n' + '\n'.join(lines) + '\n' + src[b:]
for arg in sys.argv[2:]:
    k, v = arg.split('=')
    src, n = re.subn(r'(G\.ASSET = \{[^}]*\b%s = )\d+' % k, r'\g<1>' + v, src)
    assert n == 1, arg
open(LUAU, 'w', encoding='utf-8', newline='\n').write(src)
print('wrote', LUAU, len(d['plants']), 'plants')
