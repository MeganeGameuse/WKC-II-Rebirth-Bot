"""Build data/rebirth_monsters.db from the WKC_Extraction monsters export (extract_monsters.py -> all_monsters.json).

Usage: python tools/build_monsters_db.py <all_monsters.json> [output_db]

Kept: monster names (FR/EN), size, body parts, HP range, the zones (maps) where each monster is met with its levels,
and the items it can drop (names only). NOT imported: weaknesses (unconfirmed meaning), raw drop values (rates and
quantities are not interpreted), quest-by-quest detail beyond the quest name, game description texts.
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / 'data' / 'rebirth_monsters.db'
SCHEMA = '''
CREATE TABLE creature(id TEXT PRIMARY KEY, fr TEXT NOT NULL, en TEXT NOT NULL, ja TEXT NOT NULL DEFAULT '', size INTEGER);
CREATE TABLE alias(base TEXT PRIMARY KEY, creature_id TEXT NOT NULL REFERENCES creature(id));
CREATE TABLE variant(id INTEGER PRIMARY KEY, creature_id TEXT NOT NULL REFERENCES creature(id), hp_lv_min INTEGER, hp_min INTEGER, hp_lv_max INTEGER, hp_max INTEGER);
CREATE TABLE place(variant_id INTEGER NOT NULL REFERENCES variant(id), type TEXT NOT NULL, map TEXT NOT NULL, quest TEXT, quest_fr TEXT, quest_en TEXT, lv_min INTEGER, lv_max INTEGER);
CREATE TABLE area(id TEXT PRIMARY KEY, fr TEXT NOT NULL, en TEXT NOT NULL, ja TEXT NOT NULL DEFAULT '');
CREATE TABLE drop_item(variant_id INTEGER NOT NULL REFERENCES variant(id), item_id TEXT NOT NULL, fr TEXT, en TEXT, PRIMARY KEY(variant_id,item_id));
CREATE TABLE part(creature_id TEXT NOT NULL REFERENCES creature(id), pos INTEGER NOT NULL, name TEXT NOT NULL, PRIMARY KEY(creature_id,pos));
CREATE INDEX place_map ON place(map);
CREATE INDEX place_variant ON place(variant_id);
CREATE INDEX variant_creature ON variant(creature_id);
'''
SMALL = {'de', 'du', 'des', 'la', 'le', 'les', 'et', 'au', 'aux', 'sur', 'sous', 'en'}


def clean_area(name):
    """Lobby-derived French names carry a '- Salon' suffix and sometimes SHOUT: tidy them."""
    if not name:
        return name
    name = re.sub(r'\s*[-–—]\s*salon\s*$', '', name.strip(), flags=re.I).strip()
    if name.isupper():
        words = name.lower().split()
        name = ' '.join(w if (i and w in SMALL) else w.capitalize() for i, w in enumerate(words))
    return name


def build(source, output=DEFAULT_DB):
    monsters = json.loads(Path(source).read_text(encoding='utf-8'))
    output = Path(output)
    tmp = output.with_suffix('.tmp'); tmp.unlink(missing_ok=True)
    c = sqlite3.connect(tmp)
    try:
        c.executescript(SCHEMA)
        vid = 0
        areas = {}
        for m in sorted(monsters, key=lambda m: (m.get('bases') or [''])[0]):
            bases = m.get('bases') or []
            if not bases or not m.get('n'):
                continue
            cid = bases[0]
            fr = (m.get('n_fr') or m['n']).strip()
            c.execute('INSERT INTO creature VALUES(?,?,?,?,?)', (cid, fr, m['n'].strip(), m.get('n_ja') or '', m.get('size')))
            for b in bases:
                c.execute('INSERT OR IGNORE INTO alias VALUES(?,?)', (b, cid))
            for pos, part in enumerate(m.get('parts') or []):
                c.execute('INSERT INTO part VALUES(?,?,?)', (cid, pos, str(part)))
            for v in m.get('variants') or []:
                vid += 1
                hp = v.get('hp') or {}
                c.execute('INSERT INTO variant VALUES(?,?,?,?,?,?)', (vid, cid, hp.get('lv_min'), hp.get('hp_min'), hp.get('lv_max'), hp.get('hp_max')))
                for p in v.get('places') or []:
                    if not p.get('map'):
                        continue
                    areas.setdefault(p['map'], (clean_area(p.get('map_name_fr') or p.get('map_name')), (p.get('map_name') or '').strip()))
                    lv = p.get('lv') or [None, None]
                    c.execute('INSERT INTO place VALUES(?,?,?,?,?,?,?,?)', (vid, p.get('type') or 'field', p['map'], p.get('quest'),
                              p.get('quest_name_fr'), p.get('quest_name'), lv[0], lv[-1]))
                for br in v.get('drops') or []:
                    for it in br.get('items') or []:
                        if it.get('k'):
                            c.execute('INSERT OR IGNORE INTO drop_item VALUES(?,?,?,?)', (vid, it['k'], it.get('n_fr') or it.get('n'), it.get('n')))
        for code, (fr, en) in sorted(areas.items()):
            c.execute('INSERT INTO area VALUES(?,?,?,?)', (code, fr or en or code, en or fr or code, ''))
        c.execute('PRAGMA user_version=1')
        c.commit()
        count = c.execute('SELECT count(*) FROM creature').fetchone()[0]
    finally:
        c.close()
    tmp.replace(output)
    return count


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_DB
    print(build(sys.argv[1], out), 'monstres ->', out)
