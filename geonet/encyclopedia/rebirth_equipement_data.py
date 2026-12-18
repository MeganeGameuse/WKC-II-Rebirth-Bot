"""Read-only weapon database (data/rebirth_equipment.db), independent from the other databases.

The database is optional: when it is missing, `available()` is False and the UI says so.
"""
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from geonet.encyclopedia.rebirth_encyclopedie_data import normalize

DB_PATH = Path(__file__).resolve().parents[2] / 'data' / 'rebirth_equipment.db'
# Display order of the categories (internal export names).
TYPE_ORDER = ('Sword', 'Shortsword', 'Cleaver', 'Longsword', 'Katana', 'Axe', 'Cudgel', 'Spear', 'Bow', 'Staff', 'Artifact', 'Other')


def name(row, lang):
    """Japanese names are optional and fall back to English, then French."""
    if lang == 'JP':
        return row.get('ja') or row.get('en') or row.get('fr')
    if lang == 'US':
        return row.get('en') or row.get('fr')
    return row.get('fr') or row.get('en')


class EquipmentDB:
    def __init__(self, path=DB_PATH):
        self.path = Path(path).resolve()

    def available(self):
        return self.path.is_file()

    def connect(self):
        c = sqlite3.connect(self.path.as_uri() + '?mode=ro', uri=True)
        c.row_factory = sqlite3.Row
        return closing(c)

    def types(self):
        with self.connect() as c:
            counts = dict(c.execute('SELECT type,count(*) FROM weapon GROUP BY type').fetchall())
        return [(t, counts[t]) for t in TYPE_ORDER if t in counts] + [(t, n) for t, n in sorted(counts.items()) if t not in TYPE_ORDER]

    def search(self, query='', wtype=None, limit=25):
        q = normalize(query.strip())
        with self.connect() as c:
            rows = c.execute('SELECT * FROM weapon WHERE (? IS NULL OR type=?)', (wtype, wtype)).fetchall()
        found = []
        for r in rows:
            keys = [normalize(r[k]) for k in ('fr', 'en', 'ja') if r[k]]
            if not q: score = 3
            elif q in keys: score = 0
            elif any(x.startswith(q) for x in keys): score = 1
            elif any(all(t in x for t in q.split()) for x in keys): score = 2
            else: continue
            found.append((score, r['lv'] or 0, r['fr'].casefold(), r['id'], dict(r)))
        return [x[4] for x in sorted(found, key=lambda x: x[:4])[:max(0, min(limit, 1000))]]

    def weapon(self, key):
        with self.connect() as c:
            r = c.execute('SELECT * FROM weapon WHERE id=?', (key,)).fetchone()
            return dict(r) if r else None

    def resolve(self, text, wtype=None):
        r = self.weapon(text)
        if r and (wtype is None or r['type'] == wtype): return [r]
        results = self.search(text, wtype, 1000)
        exact = [r for r in results if normalize(text) in [normalize(r[k]) for k in ('fr', 'en', 'ja') if r[k]]]
        return exact or results

    def recipes(self, weapon):
        """Recipes with ingredients; ingredient rows carry fr/en/ja names and `weapon` True for weapon ingredients."""
        out = []
        with self.connect() as c:
            for r in c.execute('SELECT * FROM recipe WHERE weapon_id=? ORDER BY id', (weapon,)).fetchall():
                mats = c.execute('''SELECT m.pos,m.ref_id,m.qty,m.upgrade,
                    COALESCE(w.fr,x.fr) AS fr, COALESCE(w.en,x.en) AS en, COALESCE(w.ja,x.ja) AS ja, w.id IS NOT NULL AS is_weapon
                    FROM recipe_mat m LEFT JOIN weapon w ON w.id=m.ref_id LEFT JOIN material x ON x.id=m.ref_id
                    WHERE m.recipe_id=? ORDER BY m.pos''', (r['id'],)).fetchall()
                out.append(dict(r, mats=[dict(m) for m in mats]))
        return out

    def used_in(self, weapon, limit=10):
        """Weapons whose recipe needs this weapon (upgrade chain)."""
        with self.connect() as c:
            return [dict(r) for r in c.execute('''SELECT DISTINCT w.* FROM recipe_mat m JOIN recipe r ON r.id=m.recipe_id JOIN weapon w ON w.id=r.weapon_id
                WHERE m.ref_id=? ORDER BY w.lv,w.fr LIMIT ?''', (weapon, limit))]

    def stats(self):
        with self.connect() as c:
            return dict(weapons=c.execute('SELECT count(*) FROM weapon').fetchone()[0], recipes=c.execute('SELECT count(*) FROM recipe').fetchone()[0])


def decode(value):
    """bonus / elem / dmg / eff are stored as text or compact JSON; return a readable string."""
    if not value: return ''
    try:
        data = json.loads(value)
    except ValueError:
        return value
    if isinstance(data, dict): return ', '.join(f'{k} {v}' for k, v in data.items())
    if isinstance(data, list): return ', '.join(str(x) for x in data)
    return str(data)
