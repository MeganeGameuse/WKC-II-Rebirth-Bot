"""Read-only game database, independent from community.sqlite3."""
import sqlite3
import unicodedata
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / 'data' / 'rebirth_game.db'
LANG_COLUMNS = {'FR':'fr','US':'en','JP':'ja'}


def normalize(value):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', value.casefold()) if not unicodedata.combining(c) or '\u3040' <= c <= '\u30ff' or c in '\u3099\u309a').replace('œ','oe').replace('æ','ae').split())


class GameDB:
    def __init__(self, path=DB_PATH):
        self.path=Path(path).resolve()
    def connect(self):
        from contextlib import closing
        c=sqlite3.connect(self.path.as_uri()+'?mode=ro', uri=True)
        c.row_factory=sqlite3.Row
        return closing(c)
    def search(self, query='', kind=None, limit=25):
        q=normalize(query.strip())
        with self.connect() as c:
            rows=c.execute('SELECT * FROM entity WHERE (? IS NULL OR kind=?)',(kind,kind)).fetchall()
        found=[]
        for r in rows:
            keys=[normalize(r[k]) for k in ('id','fr','en','ja') if r[k]]
            if not q: score=3
            elif q in keys: score=0
            elif any(x.startswith(q) for x in keys): score=1
            elif any(all(t in x for t in q.split()) for x in keys): score=2
            else: continue
            found.append((score,r['fr'].casefold(),r['id'],dict(r)))
        return [r[3] for r in sorted(found)[:max(0,min(limit,1000))]]
    def entity(self, key):
        with self.connect() as c:
            r=c.execute('SELECT * FROM entity WHERE id=?',(key,)).fetchone()
            return dict(r) if r else None
    def resolve(self, text, kind=None):
        r=self.entity(text)
        if r and (kind is None or r['kind']==kind): return [r]
        results=self.search(text,kind)
        exact=[r for r in results if normalize(text) in [normalize(r[k]) for k in ('fr','en','ja') if r[k]]]
        return exact or results
    def groups(self, monster):
        with self.connect() as c:
            return [dict(r) for r in c.execute('SELECT * FROM enemy_group WHERE monster_id=? ORDER BY id',(monster,))]
    def hp(self, monster, level=None):
        with self.connect() as c:
            return [dict(r) for r in c.execute('SELECT * FROM hp WHERE monster_id=? AND (? IS NULL OR level=?) ORDER BY profile_id,level',(monster,level,level))]
    def monster_items(self, monster):
        with self.connect() as c:
            return [dict(r) for r in c.execute('''SELECT DISTINCT e.*, d.table_id FROM enemy_group g JOIN drop_ref d ON d.table_id=g.table_id JOIN entity e ON e.id=d.item_id WHERE g.monster_id=? ORDER BY e.fr,d.table_id''',(monster,))]
    def item_sources(self, item):
        with self.connect() as c:
            return [dict(r) for r in c.execute('''SELECT e.*,g.table_id,g.context,COUNT(DISTINCT g.id) AS definitions FROM drop_ref d JOIN enemy_group g ON d.table_id=g.table_id JOIN entity e ON e.id=g.monster_id WHERE d.item_id=? GROUP BY e.id,g.table_id,g.context ORDER BY e.fr,g.table_id,g.context''',(item,))]
    def stats(self):
        with self.connect() as c:
            return {k:c.execute(sql).fetchone()[0] for k,sql in {'monsters':"SELECT count(*) FROM entity WHERE kind='monster'",'items':"SELECT count(*) FROM entity WHERE kind='item'",'groups':'SELECT count(*) FROM enemy_group','hp':'SELECT count(*) FROM hp','drops':'SELECT count(*) FROM drop_ref','tables':'SELECT count(DISTINCT table_id) FROM drop_ref'}.items()}


def name(row, lang):
    return row.get(LANG_COLUMNS.get(lang,'fr')) or row['fr'] or row['en'] or row['id']
