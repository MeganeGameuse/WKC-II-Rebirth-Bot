"""Persistent, append-only photo revisions with a single active illustration."""
from datetime import datetime, timezone

MAX_IMAGE = 2 * 1024 * 1024

def now(): return datetime.now(timezone.utc).isoformat()

def image_type(data):
    # Same accepted formats as avatar. Signature/size check, not full decoding.
    if not isinstance(data, bytes) or len(data)>MAX_IMAGE: return None
    if len(data)>=33 and data.startswith(b'\x89PNG\r\n\x1a\n') and data[12:16]==b'IHDR':
        w,h=int.from_bytes(data[16:20],'big'),int.from_bytes(data[20:24],'big')
        if 0<w<=8192 and 0<h<=8192: return 'png'
    if len(data)>16 and data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'): return 'jpg'
    if len(data)>20 and data[:4]==b'RIFF' and data[8:12]==b'WEBP' and int.from_bytes(data[4:8],'little')+8==len(data): return 'webp'
    return None

def migrate(db):
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_monster_photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER NOT NULL,
            monster TEXT NOT NULL, uid INTEGER NOT NULL, image BLOB, ext TEXT NOT NULL,
            source TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')),
            created TEXT NOT NULL, reviewer INTEGER, reviewed TEXT)''')
        # Keep every approved revision immutable. Migrate the original unique
        # approved row into a single active pointer, without changing its bytes.
        db.execute("""CREATE TABLE IF NOT EXISTS rebirth_monster_photo_current (
            guild_id INTEGER NOT NULL, monster TEXT NOT NULL, photo_id INTEGER NOT NULL UNIQUE,
            PRIMARY KEY(guild_id,monster), FOREIGN KEY(photo_id) REFERENCES rebirth_monster_photos(id))""")
        if 'replaces_id' not in {r[1] for r in db.execute('PRAGMA table_info(rebirth_monster_photos)')}:
            db.execute('ALTER TABLE rebirth_monster_photos ADD COLUMN replaces_id INTEGER')
        db.execute("""INSERT OR IGNORE INTO rebirth_monster_photo_current(guild_id,monster,photo_id)
            SELECT guild_id,monster,id FROM rebirth_monster_photos WHERE status='approved'""")
        db.execute('DROP INDEX IF EXISTS rebirth_monster_photo_one')
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS rebirth_monster_photo_pending ON rebirth_monster_photos(guild_id,monster,uid) WHERE status='pending'")
        db.execute('''CREATE TRIGGER IF NOT EXISTS rebirth_monster_photo_lock_update BEFORE UPDATE ON rebirth_monster_photos WHEN OLD.status='approved' BEGIN SELECT RAISE(ABORT,'approved photo is locked'); END''')
        db.execute('''CREATE TRIGGER IF NOT EXISTS rebirth_monster_photo_lock_delete BEFORE DELETE ON rebirth_monster_photos WHEN OLD.status='approved' BEGIN SELECT RAISE(ABORT,'approved photo is locked'); END''')

def current_id(db,gid,monster):
    row=db.execute('SELECT photo_id FROM rebirth_monster_photo_current WHERE guild_id=? AND monster=?',(gid,monster)).fetchone()
    return row[0] if row else None

def approved(db,gid,monster):
    return db.execute("""SELECT p.image,p.ext,p.source FROM rebirth_monster_photo_current c
        JOIN rebirth_monster_photos p ON p.id=c.photo_id AND p.guild_id=c.guild_id AND p.monster=c.monster
        WHERE c.guild_id=? AND c.monster=? AND p.status='approved'""",(gid,monster)).fetchone()

def get(db,gid,pid):
    row=db.execute('SELECT id,monster,uid,image,ext,source,status FROM rebirth_monster_photos WHERE guild_id=? AND id=?',(gid,pid)).fetchone()
    return row

def pending(db,gid,limit=100,after=0):
    return [r[0] for r in db.execute("SELECT id FROM rebirth_monster_photos WHERE guild_id=? AND status='pending' AND id>? ORDER BY id LIMIT ?",(gid,after,limit))]

def submit(db,gid,monster,uid,data,source='capture'):
    ext=image_type(data)
    if not ext or source not in ('capture','guide'): return 'invalid',None
    with db:
        # Acquire write lock before inspecting quotas; never await in this transaction.
        db.execute('UPDATE rebirth_monster_photos SET reviewer=reviewer WHERE 0')
        active=current_id(db,gid,monster)
        old=approved(db,gid,monster)
        if old and old[0]==data: return 'same',None
        if db.execute("SELECT 1 FROM rebirth_monster_photos WHERE guild_id=? AND monster=? AND uid=? AND status='pending'",(gid,monster,uid)).fetchone(): return 'duplicate',None
        if db.execute("SELECT count(*) FROM rebirth_monster_photos WHERE guild_id=? AND status='pending'",(gid,)).fetchone()[0]>=60: return 'quota',None
        if db.execute("SELECT count(*) FROM rebirth_monster_photos WHERE guild_id=? AND uid=? AND status='pending'",(gid,uid)).fetchone()[0]>=3: return 'quota',None
        if db.execute("SELECT count(*) FROM rebirth_monster_photos WHERE guild_id=? AND monster=? AND status='pending'",(gid,monster)).fetchone()[0]>=5: return 'quota',None
        cur=db.execute("INSERT INTO rebirth_monster_photos(guild_id,monster,uid,image,ext,source,status,created,replaces_id) VALUES(?,?,?,?,?,?,'pending',?,?)",(gid,monster,uid,data,ext,source,now(),active))
        return 'pending',cur.lastrowid

def decide(db,gid,pid,reviewer,accept):
    with db:
        db.execute('UPDATE rebirth_monster_photos SET reviewer=reviewer WHERE 0')
        row=get(db,gid,pid)
        if not row or row[6]!='pending': return 'closed'
        expected=db.execute('SELECT replaces_id FROM rebirth_monster_photos WHERE guild_id=? AND id=?',(gid,pid)).fetchone()[0]
        if accept and expected!=current_id(db,gid,row[1]):
            db.execute("UPDATE rebirth_monster_photos SET status='rejected',image=NULL,reviewer=?,reviewed=? WHERE id=? AND guild_id=? AND status='pending'",(reviewer,now(),pid,gid))
            return 'stale'
        stamp=now()
        if accept:
            db.execute("UPDATE rebirth_monster_photos SET status='approved',reviewer=?,reviewed=? WHERE id=? AND guild_id=? AND status='pending'",(reviewer,stamp,pid,gid))
            db.execute('''INSERT INTO rebirth_monster_photo_current(guild_id,monster,photo_id) VALUES(?,?,?)
                ON CONFLICT(guild_id,monster) DO UPDATE SET photo_id=excluded.photo_id''',(gid,row[1],pid))
            db.execute("UPDATE rebirth_monster_photos SET status='rejected',image=NULL,reviewer=?,reviewed=? WHERE guild_id=? AND monster=? AND status='pending'",(reviewer,stamp,gid,row[1]))
            return 'approved'
        db.execute("UPDATE rebirth_monster_photos SET status='rejected',image=NULL,reviewer=?,reviewed=? WHERE id=? AND guild_id=? AND status='pending'",(reviewer,stamp,pid,gid))
        return 'rejected'
