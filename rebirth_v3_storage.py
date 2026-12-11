"""Additive SQLite migration, independent from Discord."""
from pathlib import Path
from datetime import datetime, timezone
import sqlite3

REQUIRED = {
    'profiles': {'uid','pseudo','platform','gr'},
    'sessions': {'id','owner','platform','activity','horaire','capacity','closed'},
    'members': {'sid','uid'},
    'roadmap': {'id','feature','status','proof'},
}

def check_schema(db):
    for table, columns in REQUIRED.items():
        found = {r[1] for r in db.execute(f'PRAGMA table_info({table})')}
        if not columns <= found:
            raise RuntimeError(f'Schéma V2.8 incompatible : {table}. Aucun démarrage V3.')

def backup(path):
    path = Path(path).resolve()
    if not path.is_file():
        raise RuntimeError(f'Base existante introuvable : {path}. Ne pas créer de base vide.')
    directory = path.parent / 'backups'
    directory.mkdir(exist_ok=True, mode=0o700)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    destination = directory / f'community-before-v3-{stamp}.sqlite3'
    with sqlite3.connect(path.as_uri()+'?mode=ro', uri=True) as src:
        check_schema(src)
        with sqlite3.connect(destination) as dst:
            src.backup(dst)
            if dst.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                raise RuntimeError('Sauvegarde SQLite invalide.')
    return destination

def migrate(db):
    check_schema(db)
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS v3_profile_details (
            uid INTEGER PRIMARY KEY, level INTEGER, speciality TEXT NOT NULL DEFAULT '',
            availability TEXT NOT NULL DEFAULT '', mentor TEXT NOT NULL DEFAULT '',
            FOREIGN KEY(uid) REFERENCES profiles(uid))''')
        db.execute('''CREATE TRIGGER IF NOT EXISTS v3_cleanup_profile AFTER DELETE ON profiles
            BEGIN DELETE FROM v3_profile_details WHERE uid=OLD.uid; END''')
        db.execute('''CREATE TABLE IF NOT EXISTS v3_session_messages (
            message_id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL,
            channel_id INTEGER NOT NULL)''')

def save_profile(db, uid, pseudo, platform, gr, level, speciality):
    with db:
        db.execute('''INSERT INTO profiles(uid,pseudo,platform,gr) VALUES(?,?,?,?)
            ON CONFLICT(uid) DO UPDATE SET pseudo=excluded.pseudo,platform=excluded.platform,gr=excluded.gr''',
            (uid,pseudo,platform,gr))
        db.execute('''INSERT INTO v3_profile_details(uid,level,speciality) VALUES(?,?,?)
            ON CONFLICT(uid) DO UPDATE SET level=excluded.level,speciality=excluded.speciality''',
            (uid,level,speciality))

def session(db, sid):
    return db.execute('''SELECT id,owner,platform,activity,horaire,capacity,closed,
        (SELECT COUNT(*) FROM members WHERE sid=s.id) FROM sessions s WHERE id=?''',(sid,)).fetchone()

def change_session(db,sid,uid,action,staff=False):
    with db:
        s=session(db,sid)
        if not s: return 'Session introuvable.'
        if s[6]: return 'Session fermée.'
        if action=='join':
            if db.execute('SELECT 1 FROM members WHERE sid=? AND uid=?',(sid,uid)).fetchone():
                return 'Tu es déjà inscrit.'
            if s[7]>=s[5]: return 'Session complète.'
            db.execute('INSERT INTO members(sid,uid) VALUES(?,?)',(sid,uid))
            return 'Inscription enregistrée.'
        if action=='leave':
            if uid==s[1]: return 'L’organisateur doit fermer la session.'
            db.execute('DELETE FROM members WHERE sid=? AND uid=?',(sid,uid))
            return 'Inscription retirée.'
        if action=='close':
            if uid!=s[1] and not staff: return 'Action réservée à l’organisateur ou au staff.'
            db.execute('UPDATE sessions SET closed=1 WHERE id=?',(sid,))
            return 'Session fermée.'
        return 'Action inconnue.'
