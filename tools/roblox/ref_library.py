# the RIVALS REFERENCE LIBRARY in the vault (owner, 3 Dec 2026: "a web graph to make it easier to grab references. Keep
# it organized"): builds References/rivals-library/index.json, library-data.js and graph.html, a local page (no server,
# nothing uploaded) that shows the library as a graph: slot -> weapon -> skin, plus the vault's other Rivals pictures
# (finishers, settings, shop, holds, VFX), with search, rarity / slot filters and click-to-open.
#
# Rivals pictures are for STYLE only (proportions, chunkiness, bevels, where detail goes): never traced or matched
# near-exactly (roblox/docs/SILHOUETTE-CHECK.md). Nothing from Rivals goes into git: the weapon list, the index and the
# pictures all live in the vault; this script holds none of it.
#
#   py -3.13 tools/roblox/ref_library.py [vault]     (default: C:\Users\soup2\Documents\JANKFIRE Vault)
#
# adding pictures: drop them in rivals-library/_inbox named "<Weapon> - <Skin>.png" (e.g. "Katana - Stellar Katana.png",
# or "Katana - default.png" for the plain weapon) and run this. each is filed into <weapon>/ and indexed. fill in
# rarity / tags / source in index.json by hand (the next run keeps them).
import json, os, re, shutil, sys, datetime

VAULT = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\soup2\Documents\JANKFIRE Vault'
LIB = os.path.join(VAULT, 'References', 'rivals-library')
IMG = ('.png', '.jpg', '.jpeg', '.webp', '.gif')
SLOTS = ['Primary', 'Secondary', 'Melee', 'Utility']
# the vault's older Rivals pictures, filed where earlier sessions put them: folder -> the group they show in
GROUPS = [
    ('References/cute-skins-research', 'skins'),
    ('Research/Skin concepts', 'skins'),
    ('References/kill-effects-emotes', 'Finishers and emotes'),
    ('References/settings', 'Settings and crosshairs'),
    ('Research/shop-gui-pictures', 'Shop and lobby'),
    ('Research/VFX packs and references', 'Hit and gun VFX'),
    ('Photos/2026-11-16 Aim and holds', 'First-person holds'),
]
WORD = re.compile(r'(^|[-_ ])rivals[-_ ]', re.I)  # ("arrival" isn't Rivals)

def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

def rel(p):
    return os.path.relpath(p, LIB).replace('\\', '/')

def main():
    os.makedirs(os.path.join(LIB, '_inbox'), exist_ok=True)
    weapons = json.load(open(os.path.join(LIB, 'weapons.json'), encoding='utf-8'))['weapons']
    by_slug = {slug(w['name']): w for w in weapons}
    for w in weapons: os.makedirs(os.path.join(LIB, slug(w['name'])), exist_ok=True)
    ipath = os.path.join(LIB, 'index.json')
    index = json.load(open(ipath, encoding='utf-8')) if os.path.exists(ipath) else {'entries': []}
    have = {e['file']: e for e in index['entries']}
    today = datetime.date.today().isoformat()
    added = 0

    def add(e):
        nonlocal added
        if e['file'] in have: return
        index['entries'].append(e); have[e['file']] = e; added += 1

    # 1. the inbox: "<Weapon> - <Skin>.ext" filed into <weapon>/
    for f in sorted(os.listdir(os.path.join(LIB, '_inbox'))):
        src = os.path.join(LIB, '_inbox', f)
        base, ext = os.path.splitext(f)
        if ext.lower() not in IMG: continue
        m = re.match(r'\s*(.+?)\s+-\s+(.+?)\s*$', base)
        w = by_slug.get(slug(m.group(1))) if m else None
        if not w:
            print('inbox: left alone (name it "<Weapon> - <Skin>"):', f); continue
        skin = m.group(2)
        dst = os.path.join(LIB, slug(w['name']), slug(skin) + ext.lower())
        n = 2
        while os.path.exists(dst):
            dst = os.path.join(LIB, slug(w['name']), '%s-%d%s' % (slug(skin), n, ext.lower())); n += 1
        shutil.move(src, dst)
        add({'kind': 'skin', 'weapon': w['name'], 'skin': skin if skin.lower() != 'default' else w['name'] + ' (default)',
             'rarity': '', 'tags': [], 'file': rel(dst), 'source': 'owner screenshot, filed ' + today})

    # 2. pictures already in a weapon folder but not indexed (put there by hand)
    for w in weapons:
        d = os.path.join(LIB, slug(w['name']))
        for f in sorted(os.listdir(d)):
            if os.path.splitext(f)[1].lower() in IMG:
                add({'kind': 'skin', 'weapon': w['name'], 'skin': os.path.splitext(f)[0].replace('-', ' ').title(),
                     'rarity': '', 'tags': [], 'file': rel(os.path.join(d, f)), 'source': 'unknown: fill in'})

    # 3. the vault's older Rivals pictures, indexed where they are (not copied)
    for folder, group in GROUPS:
        root = os.path.join(VAULT, *folder.split('/'))
        if not os.path.isdir(root): continue
        for dp, _, fs in os.walk(root):
            for f in sorted(fs):
                if os.path.splitext(f)[1].lower() not in IMG or not WORD.search(' ' + f): continue
                p = os.path.join(dp, f)
                words = re.sub(r'(^|[-_ ])rivals[-_ ]', ' ', os.path.splitext(f)[0], flags=re.I).replace('_', ' ').replace('-', ' ').split()
                if group == 'skins':
                    # "<skin word> <weapon> <what is special>": the weapon is the first word that names one
                    wname, at = None, -1
                    for i, wd in enumerate(words):
                        for w in weapons:
                            ws = w['name'].lower().split()
                            if wd.lower() == ws[-1] or (wd.lower() == 'rifle' and w['name'] == 'Assault Rifle'):
                                wname, at = w['name'], i; break
                        if wname: break
                    if wname:
                        add({'kind': 'skin', 'weapon': wname, 'skin': ' '.join(words[:at + 1]).title(), 'rarity': '',
                             'tags': [t for t in words[at + 1:] if len(t) > 2 and t.lower() not in ('and', 'the', 'with')], 'file': rel(p),
                             'source': 'vault (%s), saved by an earlier research session' % folder})
                        continue
                add({'kind': 'ref', 'group': group if group != 'skins' else 'Skin concepts', 'name': ' '.join(words).capitalize(),
                     'tags': [], 'file': rel(p), 'source': 'vault (%s), saved by an earlier research session' % folder})

    # drop entries whose file is gone
    index['entries'] = [e for e in index['entries'] if os.path.exists(os.path.join(LIB, *e['file'].split('/')))]
    index['entries'].sort(key=lambda e: (e['kind'], e.get('weapon') or e.get('group'), e.get('skin') or e.get('name')))
    index['built'] = today
    index['note'] = ('Rivals pictures for STYLE reference only (proportions, chunkiness, bevels, where detail goes). '
                     'Never traced or matched near-exactly; never in git. Edit rarity / tags / source here; '
                     'rebuild with tools/roblox/ref_library.py.')
    json.dump(index, open(ipath, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    data = {'built': today, 'slots': SLOTS, 'weapons': weapons, 'entries': index['entries']}
    with open(os.path.join(LIB, 'library-data.js'), 'w', encoding='utf-8') as fh:
        fh.write('// built by tools/roblox/ref_library.py; do not edit (edit index.json, then rebuild)\nwindow.LIB = ')
        json.dump(data, fh, ensure_ascii=False)
        fh.write(';\n')
    page = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ref_library_graph.html')
    shutil.copyfile(page, os.path.join(LIB, 'graph.html'))
    skins = sum(1 for e in index['entries'] if e['kind'] == 'skin')
    refs = sum(1 for e in index['entries'] if e['kind'] == 'ref')
    with_pics = len({e['weapon'] for e in index['entries'] if e['kind'] == 'skin'})
    print('library: %d weapons (%d with pictures), %d skin pictures, %d other pictures; %d new this run' % (
        len(weapons), with_pics, skins, refs, added))
    print('graph:', os.path.join(LIB, 'graph.html'))

if __name__ == '__main__':
    main()
