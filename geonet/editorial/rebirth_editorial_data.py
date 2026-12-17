"""Static approved editorial catalogue and additive publication journal."""
import json
from pathlib import Path
from datetime import datetime, timezone

GUILD_ID = 1580189456529494162
CATALOG = json.loads(Path(__file__).with_name('catalogue.json').read_text(encoding='utf-8'))
ROOMS = {r['key']:r for r in CATALOG['rooms']}
CATEGORIES = CATALOG['categories']


def marker(key):
    return 'White Knight Chronicle Rebirth • Index éditorial • '+key


def publishable(room):
    return room['kind'] in ('text','forum') and not room['protected']


def migrate(db):
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_editorial_posts (
            gid INTEGER NOT NULL, room TEXT NOT NULL, channel_id INTEGER NOT NULL,
            thread_id INTEGER, message_id INTEGER, state TEXT NOT NULL,
            PRIMARY KEY(gid,room))''')
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_editorial_reviews (
            gid INTEGER NOT NULL, room TEXT NOT NULL, actor INTEGER NOT NULL,
            decision TEXT NOT NULL, created_at TEXT NOT NULL, PRIMARY KEY(gid,room))''')
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_editorial_log (
            id INTEGER PRIMARY KEY, gid INTEGER NOT NULL, room TEXT NOT NULL,
            actor INTEGER NOT NULL, action TEXT NOT NULL, created_at TEXT NOT NULL)''')


def get(db,key):
    return db.execute('SELECT channel_id,thread_id,message_id,state FROM rebirth_editorial_posts WHERE gid=? AND room=?',(GUILD_ID,key)).fetchone()


def reserve(db,key,channel):
    with db:
        return db.execute('INSERT OR IGNORE INTO rebirth_editorial_posts VALUES(?,?,?,NULL,NULL,?)',(GUILD_ID,key,channel,'pending')).rowcount==1


def save(db,key,channel,thread,message,actor,action):
    with db:
        db.execute('''INSERT INTO rebirth_editorial_posts VALUES(?,?,?,?,?,?)
            ON CONFLICT(gid,room) DO UPDATE SET channel_id=excluded.channel_id,thread_id=excluded.thread_id,message_id=excluded.message_id,state=excluded.state''',(GUILD_ID,key,channel,thread,message,'published'))
        db.execute('INSERT INTO rebirth_editorial_log(gid,room,actor,action,created_at) VALUES(?,?,?,?,?)',(GUILD_ID,key,actor,action,datetime.now(timezone.utc).isoformat()))


def review(db,key,actor,decision):
    if key not in ROOMS or decision not in ('conserver','publie'): raise ValueError('Décision inconnue.')
    with db:
        db.execute('INSERT INTO rebirth_editorial_reviews VALUES(?,?,?,?,?) ON CONFLICT(gid,room) DO UPDATE SET actor=excluded.actor,decision=excluded.decision,created_at=excluded.created_at',(GUILD_ID,key,actor,decision,datetime.now(timezone.utc).isoformat()))


def reviewed(db,key):
    row=db.execute('SELECT decision FROM rebirth_editorial_reviews WHERE gid=? AND room=?',(GUILD_ID,key)).fetchone()
    return row[0] if row else None
