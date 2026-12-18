"""Build data/rebirth_equipment.db from the WKC_Extraction exports (v3).

Usage: python tools/build_equipment_db.py [export_dir] [output_db]

The export directory must contain index.json, materials.json and one <type>.json per
weapon type. Game description texts (fields d / d_fr) are deliberately NOT imported:
only names, numeric statistics and recipes are kept in the public repository.
Japanese names are optional (fields n_ja / item_ja) and fall back to English in the UI.
"""
import json
import sqlite3
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / 'data' / 'sources' / 'equipement'
DEFAULT_DB = ROOT / 'data' / 'rebirth_equipment.db'
SKIP = {'index.json', 'materials.json', 'all_weapons.json'}
SCHEMA = '''
CREATE TABLE weapon(id TEXT PRIMARY KEY, type TEXT NOT NULL, fr TEXT NOT NULL, en TEXT NOT NULL, ja TEXT NOT NULL DEFAULT '',
  lv INTEGER, gr INTEGER, atk INTEGER, mag INTEGER, wt TEXT, maxup INTEGER, price INTEGER, bonus TEXT, elem TEXT, dmg TEXT, eff TEXT);
CREATE TABLE material(id TEXT PRIMARY KEY, fr TEXT NOT NULL, en TEXT NOT NULL, ja TEXT NOT NULL DEFAULT '');
CREATE TABLE recipe(id INTEGER PRIMARY KEY, weapon_id TEXT NOT NULL REFERENCES weapon(id), station TEXT, qty INTEGER, cost INTEGER, rank INTEGER);
CREATE TABLE recipe_mat(recipe_id INTEGER NOT NULL REFERENCES recipe(id), pos INTEGER NOT NULL, ref_id TEXT NOT NULL, qty INTEGER, upgrade INTEGER,
  PRIMARY KEY(recipe_id,pos));
CREATE INDEX weapon_type ON weapon(type);
CREATE INDEX recipe_weapon ON recipe(weapon_id);
'''


def text(value):
    """Store scalars as text and lists/dicts as compact JSON; None stays NULL."""
    if value is None or value == '':
        return None
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value)


def label(value):
    """Readable text for the extractor's nested stats: elements [[name, level, icon]], effects [[name, icon]],
    damage {type: level}, bonus {stat: value}. Icons are dropped."""
    if not value:
        return None
    if isinstance(value, dict):
        return ', '.join(f'{k} {v}' for k, v in value.items())
    if isinstance(value, list):
        parts = []
        for x in value:
            if isinstance(x, (list, tuple)):
                parts.append(' '.join(str(y) for y in x[:2] if y is not None and not str(y).startswith('ico_')))
            else:
                parts.append(str(x))
        return ', '.join(p for p in parts if p) or None
    return str(value)


def stat(w, key):
    """Statistics live in w['st'] in the extractor's JSON; flat keys (CSV-like rows) are also accepted."""
    st = w.get('st') or {}
    return st[key] if key in st else w.get(key)


def num(value):
    try:
        return None if value in (None, '') else int(value)
    except (TypeError, ValueError):
        return None


def flt(value):
    try:
        return None if value in (None, '') else float(value)
    except (TypeError, ValueError):
        return None


def build(source=DEFAULT_SOURCE, output=DEFAULT_DB):
    source, output = Path(source), Path(output)
    weapons = []
    for path in sorted(source.glob('*.json')):
        if path.name in SKIP:
            continue
        weapons.extend(json.loads(path.read_text(encoding='utf-8')))
    if not weapons and (source / 'all_weapons.json').exists():
        # A single combined export is enough; per-type files are optional.
        weapons = json.loads((source / 'all_weapons.json').read_text(encoding='utf-8'))
    materials = json.loads((source / 'materials.json').read_text(encoding='utf-8')) if (source / 'materials.json').exists() else []
    tmp = output.with_suffix('.tmp')
    tmp.unlink(missing_ok=True)
    c = sqlite3.connect(tmp)
    try:
        c.executescript(SCHEMA)
        for w in weapons:
            code = w.get('k')
            if not code or not w.get('n'):
                continue
            c.execute('INSERT OR REPLACE INTO weapon VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', (
                code, w.get('type') or 'Other', w.get('n_fr') or w['n'], w['n'], w.get('n_ja') or '',
                num(stat(w, 'lv')), num(stat(w, 'gr')), num(stat(w, 'atk')), num(stat(w, 'mag')), text(stat(w, 'wt')), num(stat(w, 'maxup')),
                num(w.get('price')), label(stat(w, 'bonus')), label(stat(w, 'elem')), label(stat(w, 'dmg')), label(stat(w, 'eff'))))
        for m in materials:
            if m.get('k') and m.get('n'):
                c.execute('INSERT OR REPLACE INTO material VALUES(?,?,?,?)', (m['k'], m.get('n_fr') or m['n'], m['n'], m.get('n_ja') or ''))
        known = {r[0] for r in c.execute('SELECT id FROM weapon UNION SELECT id FROM material')}
        rid = 0
        for w in weapons:
            if not w.get('k') or not w.get('n'):
                continue
            for r in w.get('recipe') or []:
                rid += 1
                c.execute('INSERT INTO recipe VALUES(?,?,?,?,?,?)', (rid, w['k'], r.get('at'), num(r.get('qty')), num(r.get('cost')), num(r.get('rank'))))
                for pos, m in enumerate(r.get('mats') or []):
                    ref = m.get('k')
                    if ref not in known:
                        # Unknown ingredient: keep it readable as a material named by the export.
                        ref = ref or 'unk_%08x' % zlib.crc32(str(m.get('item')).encode())
                        c.execute('INSERT OR IGNORE INTO material VALUES(?,?,?,?)', (ref, m.get('item_fr') or m.get('item') or ref, m.get('item') or ref, ''))
                        known.add(ref)
                    c.execute('INSERT INTO recipe_mat VALUES(?,?,?,?,?)', (rid, pos, ref, num(m.get('qty')), num(m.get('upgrade')) or 0))
        c.execute('PRAGMA user_version=1')
        c.commit()
        count = c.execute('SELECT count(*) FROM weapon').fetchone()[0]
    finally:
        c.close()
    tmp.replace(output)
    return count


if __name__ == '__main__':
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_DB
    print(build(src, out), 'armes ->', out)
