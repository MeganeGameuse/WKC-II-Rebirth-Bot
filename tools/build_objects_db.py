"""Build data/rebirth_objects.db from the WKC_Extraction items export (extract_items.py -> all_items.json).

Usage: python tools/build_objects_db.py <all_items.json> [output_db]

Everything that is not a weapon: armor, shields, accessories, consumables, materials, trade goods, key items,
artifact equipment, Georama parts, quest tokens. Game description texts (d / d_fr), 3D model paths and icon
coordinates are deliberately NOT imported: only names, numeric statistics, prices and recipes are kept.
Quest-specific variants (ids containing '@') are skipped.
"""
import json
import sqlite3
import sys
import zlib
from pathlib import Path
try:
    from tools.build_equipment_db import label, num, text
except ImportError:      # run as `python tools/build_objects_db.py`
    from build_equipment_db import label, num, text

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / 'data' / 'rebirth_objects.db'
SCHEMA = '''
CREATE TABLE object(id TEXT PRIMARY KEY, cat TEXT NOT NULL, sub TEXT, fr TEXT NOT NULL, en TEXT NOT NULL, ja TEXT NOT NULL DEFAULT '',
  lv INTEGER, gr INTEGER, def INTEGER, res INTEGER, wt TEXT, maxup INTEGER, price INTEGER, bonus TEXT, elem TEXT, ares TEXT);
CREATE TABLE recipe(id INTEGER PRIMARY KEY, object_id TEXT NOT NULL REFERENCES object(id), station TEXT, qty INTEGER, cost INTEGER, rank INTEGER);
CREATE TABLE recipe_mat(recipe_id INTEGER NOT NULL REFERENCES recipe(id), pos INTEGER NOT NULL, ref_id TEXT NOT NULL, qty INTEGER, upgrade INTEGER,
  fr TEXT, en TEXT, PRIMARY KEY(recipe_id,pos));
CREATE TABLE used_in(object_id TEXT NOT NULL REFERENCES object(id), pos INTEGER NOT NULL, ref_id TEXT NOT NULL, fr TEXT, en TEXT, PRIMARY KEY(object_id,pos));
CREATE INDEX object_cat ON object(cat);
'''


def build(source, output=DEFAULT_DB):
    rows = json.loads(Path(source).read_text(encoding='utf-8'))
    output = Path(output)
    tmp = output.with_suffix('.tmp'); tmp.unlink(missing_ok=True)
    c = sqlite3.connect(tmp)
    seen = set()
    try:
        c.executescript(SCHEMA)
        kept = []
        for r in sorted(rows, key=lambda r: r.get('k') or ''):
            code = r.get('k')
            if not code or not r.get('n') or '@' in str(r.get('id', '')) or code in seen or r.get('c') in ('Weapons', 'Artifact Weapons'):
                continue
            seen.add(code); kept.append(r)
            st = r.get('st') or {}
            c.execute('INSERT INTO object VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', (
                code, r.get('c') or 'Other', r.get('s'), r.get('n_fr') or r['n'], r['n'], r.get('n_ja') or '',
                num(st.get('lv')), num(st.get('gr')), num(st.get('def')), num(st.get('res')), text(st.get('wt')), num(st.get('maxup')),
                num(r.get('price')), label(st.get('bonus')), label(st.get('elem')), label(st.get('ares'))))
        rid = 0
        for r in kept:
            for rec in r.get('recipe') or []:
                rid += 1
                c.execute('INSERT INTO recipe VALUES(?,?,?,?,?,?)', (rid, r['k'], rec.get('at'), num(rec.get('qty')), num(rec.get('cost')), num(rec.get('rank'))))
                for pos, m in enumerate(rec.get('mats') or []):
                    ref = m.get('k') or 'unk_%08x' % zlib.crc32(str(m.get('item')).encode())
                    c.execute('INSERT INTO recipe_mat VALUES(?,?,?,?,?,?,?)', (rid, pos, ref, num(m.get('qty')), num(m.get('upgrade')) or 0, m.get('item_fr') or m.get('item'), m.get('item')))
            for pos, u in enumerate(r.get('used_in') or []):
                if u.get('k'):
                    c.execute('INSERT OR IGNORE INTO used_in VALUES(?,?,?,?,?)', (r['k'], pos, u['k'], u.get('n_fr') or u.get('n'), u.get('n')))
        c.execute('PRAGMA user_version=1')
        c.commit()
        count = c.execute('SELECT count(*) FROM object').fetchone()[0]
    finally:
        c.close()
    tmp.replace(output)
    return count


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_DB
    print(build(sys.argv[1], out), 'objets ->', out)
