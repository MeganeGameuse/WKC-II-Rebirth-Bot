"""Additive SQLite storage for player-authored builds, scoped to a Discord guild."""

LIMIT = 30
PAGE = 8
FIELDS = {'title': 80, 'weapon': 80, 'speciality': 80, 'version': 60,
          'equipment': 800, 'skills': 800, 'stats': 600, 'strategy': 800}


def migrate(db):
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_builds (
          id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER NOT NULL,
          owner INTEGER NOT NULL, title TEXT NOT NULL, weapon TEXT NOT NULL,
          speciality TEXT NOT NULL DEFAULT '', version TEXT NOT NULL DEFAULT '',
          equipment TEXT NOT NULL DEFAULT '', skills TEXT NOT NULL DEFAULT '',
          stats TEXT NOT NULL DEFAULT '', strategy TEXT NOT NULL DEFAULT '',
          public INTEGER NOT NULL DEFAULT 0 CHECK(public IN (0,1)))''')
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_build_favorites (
          guild_id INTEGER NOT NULL, uid INTEGER NOT NULL, bid INTEGER NOT NULL,
          PRIMARY KEY(guild_id,uid,bid))''')
        db.execute('CREATE INDEX IF NOT EXISTS rebirth_builds_guild ON rebirth_builds(guild_id,public,id)')
        db.execute('''CREATE TRIGGER IF NOT EXISTS rebirth_build_cleanup AFTER DELETE ON rebirth_builds
          BEGIN DELETE FROM rebirth_build_favorites WHERE bid=OLD.id AND guild_id=OLD.guild_id; END''')


def clean(values):
    result = {}
    for key, value in values.items():
        if key not in FIELDS: raise ValueError('Champ inconnu.')
        if not isinstance(value, str): raise ValueError('Valeur invalide.')
        value = value.strip()
        if len(value) > FIELDS[key] or (key in ('title','weapon') and not value):
            raise ValueError('Vérifie les champs obligatoires et leur longueur.')
        result[key] = value
    return result


def create(db, gid, uid, values):
    values = clean(values)
    if not values.get('title') or not values.get('weapon'): raise ValueError('Nom et arme obligatoires.')
    with db:
        if db.execute('SELECT COUNT(*) FROM rebirth_builds WHERE guild_id=? AND owner=?',(gid,uid)).fetchone()[0] >= LIMIT:
            raise ValueError(f'Limite de {LIMIT} builds atteinte.')
        return db.execute('INSERT INTO rebirth_builds(guild_id,owner,title,weapon,speciality,version) VALUES(?,?,?,?,?,?)',
            (gid,uid,values['title'],values['weapon'],values.get('speciality',''),values.get('version',''))).lastrowid


def owned(db, gid, uid, bid):
    return bool(db.execute('SELECT 1 FROM rebirth_builds WHERE guild_id=? AND id=? AND owner=?',(gid,bid,uid)).fetchone())


def update(db, gid, uid, bid, values):
    values = clean(values)
    if not values: return False
    # Column names only come from the fixed FIELDS allowlist.
    with db:
        return db.execute('UPDATE rebirth_builds SET '+','.join(k+'=?' for k in values)+' WHERE guild_id=? AND owner=? AND id=?',(*values.values(),gid,uid,bid)).rowcount == 1


def get(db, gid, uid, bid):
    c = db.execute('''SELECT id,owner,title,weapon,speciality,version,equipment,skills,stats,strategy,public
        FROM rebirth_builds WHERE guild_id=? AND id=? AND (owner=? OR public=1)''',(gid,bid,uid))
    row = c.fetchone()
    return dict(zip((x[0] for x in c.description),row)) if row else None


def visibility(db, gid, uid, bid, public):
    with db:
        return db.execute('UPDATE rebirth_builds SET public=? WHERE guild_id=? AND owner=? AND id=?',(int(bool(public)),gid,uid,bid)).rowcount == 1


def delete(db, gid, uid, bid):
    with db:
        return db.execute('DELETE FROM rebirth_builds WHERE guild_id=? AND owner=? AND id=?',(gid,uid,bid)).rowcount == 1


def favorite(db, gid, uid, bid):
    return bool(db.execute('SELECT 1 FROM rebirth_build_favorites WHERE guild_id=? AND uid=? AND bid=?',(gid,uid,bid)).fetchone())


def toggle_favorite(db, gid, uid, bid):
    with db:
        if not get(db,gid,uid,bid): raise ValueError('Build inaccessible.')
        if favorite(db,gid,uid,bid):
            db.execute('DELETE FROM rebirth_build_favorites WHERE guild_id=? AND uid=? AND bid=?',(gid,uid,bid)); return False
        db.execute('INSERT INTO rebirth_build_favorites VALUES(?,?,?)',(gid,uid,bid)); return True


def listing(db, gid, uid, mode='public', query='', page=0):
    if mode not in ('public','mine','favorites'): raise ValueError('Rubrique inconnue.')
    # instr avoids SQL wildcard surprises; Unicode casefold is applied in Python on bounded titles.
    scope = {'public':'b.public=1', 'mine':'b.owner=?', 'favorites':'''(b.public=1 OR b.owner=?) AND EXISTS
        (SELECT 1 FROM rebirth_build_favorites f WHERE f.guild_id=b.guild_id AND f.bid=b.id AND f.uid=?)'''}
    args = [gid] + ([] if mode=='public' else [uid] if mode=='mine' else [uid,uid])
    rows = db.execute('SELECT b.id,b.title,b.weapon,b.speciality,b.version,b.public FROM rebirth_builds b WHERE b.guild_id=? AND '+scope[mode]+' ORDER BY b.id DESC',args).fetchall()
    query = query.strip().casefold()
    if query: rows = [r for r in rows if query in ' '.join(r[1:5]).casefold()]
    last=max(0,(len(rows)-1)//PAGE); page=min(max(0,page),last)
    return rows[page*PAGE:(page+1)*PAGE],page,last,len(rows)
