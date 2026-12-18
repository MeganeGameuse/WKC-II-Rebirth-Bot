"""Read-only database of all non-weapon game objects (data/rebirth_objects.db). Optional: absent = no objects."""
import sqlite3
from contextlib import closing
from pathlib import Path
from geonet.encyclopedia.rebirth_encyclopedie_data import normalize

DB_PATH = Path(__file__).resolve().parents[2] / 'data' / 'rebirth_objects.db'
CAT_ORDER = ('Armor', 'Shields', 'Accessories', 'Consumables', 'Materials', 'Trade Goods', 'Key Items', 'Artifact Armor', 'Artifact Shields',
             'Artifact Accessories', 'Quest Tokens', 'Special Parts', 'Georama Parts')


class ObjectDB:
    def __init__(self, path=DB_PATH):
        self.path = Path(path).resolve()

    def available(self): return self.path.is_file()

    def connect(self):
        c = sqlite3.connect(self.path.as_uri() + '?mode=ro', uri=True)
        c.row_factory = sqlite3.Row
        return closing(c)

    def categories(self):
        with self.connect() as c:
            counts = dict(c.execute('SELECT cat,count(*) FROM object GROUP BY cat').fetchall())
        return [(k, counts[k]) for k in CAT_ORDER if k in counts] + [(k, n) for k, n in sorted(counts.items()) if k not in CAT_ORDER]

    def search(self, query='', cat=None, limit=25, exclude=()):
        q = normalize(query.strip()); skip = set(exclude)
        with self.connect() as c:
            rows = c.execute('SELECT * FROM object WHERE (? IS NULL OR cat=?)', (cat, cat)).fetchall()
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

    def get(self, key):
        with self.connect() as c:
            r = c.execute('SELECT * FROM object WHERE id=?', (key,)).fetchone()
            return dict(r) if r else None

    def resolve(self, text, cat=None, exclude=()):
        r = self.get(text)
        if r and (cat is None or r['cat'] == cat) and r['id'] not in set(exclude): return [r]
        results = self.search(text, cat, 5000, exclude)
        exact = [r for r in results if normalize(text) in [normalize(r[k]) for k in ('fr', 'en', 'ja') if r[k]]]
        return exact or results

    def recipes(self, key):
        out = []
        with self.connect() as c:
            for r in c.execute('SELECT * FROM recipe WHERE object_id=? ORDER BY id', (key,)).fetchall():
                out.append(dict(r, mats=[dict(m) for m in c.execute('SELECT * FROM recipe_mat WHERE recipe_id=? ORDER BY pos', (r['id'],))]))
        return out

    def used_in(self, key, limit=60):
        with self.connect() as c:
            return [dict(r) for r in c.execute('SELECT * FROM used_in WHERE object_id=? ORDER BY pos LIMIT ?', (key, limit))]

    def count(self):
        with self.connect() as c: return c.execute('SELECT count(*) FROM object').fetchone()[0]
