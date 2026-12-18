"""Read-only database of all monsters by zone (data/rebirth_monsters.db). Optional: absent = Balastor monsters only."""
import sqlite3
from contextlib import closing
from pathlib import Path
from geonet.encyclopedia.rebirth_encyclopedie_data import normalize

DB_PATH = Path(__file__).resolve().parents[2] / 'data' / 'rebirth_monsters.db'


class MonsterDB:
    def __init__(self, path=DB_PATH):
        self.path = Path(path).resolve()

    def available(self): return self.path.is_file()

    def connect(self):
        c = sqlite3.connect(self.path.as_uri() + '?mode=ro', uri=True)
        c.row_factory = sqlite3.Row
        return closing(c)

    def _search(self, table, query, limit, exclude):
        q = normalize(query.strip()); skip = set(exclude)
        with self.connect() as c:
            rows = c.execute(f'SELECT * FROM {table}').fetchall()
        found = []
        for r in rows:
            if r['id'] in skip: continue
            keys = [normalize(r[k]) for k in ('id', 'fr', 'en', 'ja') if r[k]]
            if not q: score = 3
            elif q in keys: score = 0
            elif any(x.startswith(q) for x in keys): score = 1
            elif any(all(t in x for t in q.split()) for x in keys): score = 2
            else: continue
            found.append((score, r['fr'].casefold(), r['id'], dict(r)))
        return [x[3] for x in sorted(found, key=lambda x: x[:3])[:max(0, min(limit, 5000))]]

    def search(self, query='', limit=25, exclude=()): return self._search('creature', query, limit, exclude)
    def search_areas(self, query='', limit=25, exclude=()): return self._search('area', query, limit, exclude)

    def _get(self, table, key):
        with self.connect() as c:
            r = c.execute(f'SELECT * FROM {table} WHERE id=?', (key,)).fetchone()
            return dict(r) if r else None

    def creature(self, key):
        """By id or by any alias code (the Balastor monsters use the same base_eXXXX codes)."""
        with self.connect() as c:
            a = c.execute('SELECT creature_id FROM alias WHERE base=?', (key,)).fetchone()
        return self._get('creature', a['creature_id'] if a else key)

    def area(self, key): return self._get('area', key)

    def areas_of(self, creature_id):
        """Zones where the monster is met: map, names, level span and kinds of place."""
        with self.connect() as c:
            rows = c.execute('''SELECT p.map, a.fr, a.en, a.ja, min(p.lv_min) AS lv_min, max(p.lv_max) AS lv_max,
                max(p.type='field') AS field, max(p.type='boss') AS boss, max(p.type='quest') AS quest
                FROM place p JOIN variant v ON v.id=p.variant_id JOIN area a ON a.id=p.map WHERE v.creature_id=?
                GROUP BY p.map ORDER BY min(p.lv_min), a.fr''', (creature_id,)).fetchall()
        return [dict(r) for r in rows]

    def creatures_in(self, area_id):
        with self.connect() as c:
            rows = c.execute('''SELECT cr.*, min(p.lv_min) AS lv_min, max(p.lv_max) AS lv_max, max(p.type='boss') AS boss
                FROM place p JOIN variant v ON v.id=p.variant_id JOIN creature cr ON cr.id=v.creature_id WHERE p.map=?
                GROUP BY cr.id ORDER BY min(p.lv_min), cr.fr''', (area_id,)).fetchall()
        return [dict(r) for r in rows]

    def hp(self, creature_id):
        with self.connect() as c:
            r = c.execute('''SELECT min(hp_lv_min) AS lv_min, min(hp_min) AS hp_min, max(hp_lv_max) AS lv_max, max(hp_max) AS hp_max
                FROM variant WHERE creature_id=? AND hp_min IS NOT NULL''', (creature_id,)).fetchone()
        return dict(r) if r and r['hp_min'] is not None else None

    def drops(self, creature_id):
        with self.connect() as c:
            return [dict(r) for r in c.execute('''SELECT DISTINCT d.item_id, d.fr, d.en FROM drop_item d JOIN variant v ON v.id=d.variant_id
                WHERE v.creature_id=? ORDER BY d.fr''', (creature_id,))]

    def parts(self, creature_id):
        with self.connect() as c:
            return [r['name'] for r in c.execute('SELECT name FROM part WHERE creature_id=? ORDER BY pos', (creature_id,))]

    def count(self):
        with self.connect() as c:
            return c.execute('SELECT count(*) FROM creature').fetchone()[0], c.execute('SELECT count(*) FROM area').fetchone()[0]
