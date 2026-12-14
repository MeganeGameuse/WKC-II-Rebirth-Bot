"""Additive SQLite migration, independent from Discord."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import sqlite3
import re
import time
from contextlib import closing
from zoneinfo import ZoneInfo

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

def backup(path, *, automatic=False):
    path = Path(path).resolve()
    if not path.is_file():
        raise RuntimeError(f'Base existante introuvable : {path}. Ne pas créer de base vide.')
    directory = path.parent / 'backups'
    directory.mkdir(exist_ok=True, mode=0o700)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    kind = 'auto' if automatic else 'manual'
    destination = directory / f'community-{kind}-{stamp}.sqlite3'
    # Never prune unknown/older/manual backups; a failed backup is never counted.
    try:
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as src:
            check_schema(src)
            with closing(sqlite3.connect(destination)) as dst:
                src.backup(dst)
                if dst.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                    raise RuntimeError('Sauvegarde SQLite invalide.')
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    if automatic:
        copies=sorted((x for x in directory.glob('community-auto-*.sqlite3') if x.is_file()),reverse=True)
        for old in copies[10:]:
            try: old.unlink()
            except OSError as exc: print(f'Sauvegarde : rotation impossible : {exc}',flush=True)
    return destination


def parse_departure(text, tz_name, now=None):
    """Accept immediate, local clock, today/tomorrow, absolute date or Discord timestamp."""
    text = text.strip().casefold()
    now = time.time() if now is None else now
    if text in ('maintenant', 'now', 'immédiat', 'immediat', 'immediately', '今すぐ'):
        return int(now)
    try:
        if re.fullmatch(r'<t:[0-9]{1,12}(?::[tTdDfFR])?>', text, re.IGNORECASE):
            stamp = int(text.split(':')[1].rstrip('>'))
        else:
            zone = ZoneInfo(tz_name or 'Europe/Paris')
            current = datetime.fromtimestamp(now, zone)
            clock = r'([0-9]{1,2})\s*[:h]\s*([0-9]{2})'
            m = re.fullmatch(r"(?:(aujourd'hui|aujourd’hui|demain|today|tomorrow|今日|明日)\s*)?" + clock, text)
            if m:
                day = current.date() + timedelta(days=int(m[1] in ('demain','tomorrow','明日')))
                local = datetime.combine(day, datetime.min.time()).replace(hour=int(m[2]), minute=int(m[3]))
            else:
                m = re.fullmatch(r'([0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{2}/[0-9]{2}/[0-9]{4})\s+' + clock, text)
                if not m:
                    raise ValueError('Format invalide')
                day = datetime.strptime(m[1], '%d/%m/%Y' if '/' in m[1] else '%Y-%m-%d').date()
                local = datetime.combine(day, datetime.min.time()).replace(hour=int(m[2]), minute=int(m[3]))
            a = local.replace(tzinfo=zone, fold=0)
            b = local.replace(tzinfo=zone, fold=1)
            if a.utcoffset() != b.utcoffset():
                raise ValueError('Heure ambiguë ou inexistante (changement d’heure).')
            stamp = int(a.timestamp())
    except (ValueError, KeyError, OverflowError) as exc:
        if 'changement d’heure' in str(exc):
            raise
        raise ValueError('Horaire : maintenant, 21h30, demain 21:30, 2026-12-15 21:30 ou horodatage Discord. Vérifie ton fuseau dans /moi.') from exc
    if not now < stamp <= now + 90*86400:
        raise ValueError('Départ passé ou au-delà de 90 jours. Choisis demain ou une autre date.')
    return stamp


def session_meta(db,sid):
    return db.execute('SELECT starts_at,expires_at,min_gr,game_version FROM rebirth_session_meta WHERE sid=?',(sid,)).fetchone()


def expire_sessions(db,now=None):
    now=int(time.time()) if now is None else now
    with db:
        ids=[r[0] for r in db.execute('SELECT s.id FROM sessions s JOIN rebirth_session_meta x ON x.sid=s.id WHERE s.closed=0 AND x.expires_at<=?',(now,))]
        db.executemany('UPDATE sessions SET closed=1 WHERE id=?',[(sid,) for sid in ids])
    return ids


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
        db.execute("""CREATE TABLE IF NOT EXISTS rebirth_session_meta (
            sid INTEGER PRIMARY KEY, starts_at INTEGER NOT NULL, expires_at INTEGER NOT NULL,
            min_gr INTEGER NOT NULL DEFAULT 0, game_version TEXT NOT NULL DEFAULT '')""")
        # Old free-text sessions have no reliable time: give them 48h from the migration.
        now=int(time.time())
        db.execute("""INSERT OR IGNORE INTO rebirth_session_meta(sid,starts_at,expires_at)
            SELECT id,0,? FROM sessions WHERE closed=0""",(now+48*3600,))
        db.execute("""CREATE TABLE IF NOT EXISTS rebirth_session_reminders (
            sid INTEGER NOT NULL, uid INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
            PRIMARY KEY(sid,uid))""")


def toggle_reminder(db,sid,uid,now=None):
    now=int(time.time()) if now is None else now
    s=session(db,sid); meta=session_meta(db,sid)
    if not s or s[6] or not meta or meta[0]<=now:
        return 'Rappel indisponible : départ passé, non daté ou session fermée.'
    if not db.execute('SELECT 1 FROM members WHERE sid=? AND uid=?',(sid,uid)).fetchone():
        return 'Inscris-toi à cette expédition avant de programmer un rappel.'
    with db:
        row=db.execute('SELECT status FROM rebirth_session_reminders WHERE sid=? AND uid=?',(sid,uid)).fetchone()
        if row:
            if row[0]!='pending': return 'Ce rappel a déjà été traité.'
            db.execute('DELETE FROM rebirth_session_reminders WHERE sid=? AND uid=?',(sid,uid))
            return 'Rappel privé désactivé.'
        db.execute('INSERT INTO rebirth_session_reminders(sid,uid) VALUES(?,?)',(sid,uid))
        return 'Rappel privé activé pour cette expédition (15 min avant le départ). Clique à nouveau pour l’annuler.'


def due_reminders(db,now=None):
    now=int(time.time()) if now is None else now
    return db.execute("""SELECT r.sid,r.uid,x.starts_at FROM rebirth_session_reminders r
        JOIN sessions s ON s.id=r.sid JOIN rebirth_session_meta x ON x.sid=r.sid
        JOIN members m ON m.sid=r.sid AND m.uid=r.uid
        WHERE r.status='pending' AND s.closed=0 AND x.starts_at>? AND x.starts_at<=?
        ORDER BY x.starts_at LIMIT 50""",(now,now+900)).fetchall()


def claim_reminder(db,sid,uid):
    with db:
        return db.execute("UPDATE rebirth_session_reminders SET status='claimed' WHERE sid=? AND uid=? AND status='pending'",(sid,uid)).rowcount==1


def finish_reminder(db,sid,uid,status):
    with db: db.execute('UPDATE rebirth_session_reminders SET status=? WHERE sid=? AND uid=?',(status,sid,uid))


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
        meta=session_meta(db,sid)
        if meta and meta[1]<=int(time.time()):
            db.execute('UPDATE sessions SET closed=1 WHERE id=?',(sid,))
            return 'Session expirée.'
        if action=='join':
            if db.execute('SELECT 1 FROM members WHERE sid=? AND uid=?',(sid,uid)).fetchone():
                return 'Tu es déjà inscrit.'
            p=db.execute('SELECT platform,gr FROM profiles WHERE uid=?',(uid,)).fetchone()
            if not p: return 'Crée ton profil avec /profil avant de rejoindre.'
            if p[0].upper()!=s[2].upper(): return 'Plateforme incompatible avec cette session.'
            if meta and p[1]<meta[2]: return f'GR minimum requis : {meta[2]}.'
            if meta and meta[3]:
                version=db.execute('SELECT game_version FROM rebirth_player_extra WHERE uid=?',(uid,)).fetchone()
                if not version or version[0].strip().casefold()!=meta[3].strip().casefold():
                    return 'Version déclarée différente ou manquante. Vérifie /moi.'
            if s[7]>=s[5]: return 'Session complète.'
            db.execute('INSERT INTO members(sid,uid) VALUES(?,?)',(sid,uid))
            return 'Inscription enregistrée.'
        if action=='leave':
            if uid==s[1]: return 'L’organisateur doit fermer la session.'
            removed=db.execute('DELETE FROM members WHERE sid=? AND uid=?',(sid,uid)).rowcount
            if removed: db.execute("DELETE FROM rebirth_session_reminders WHERE sid=? AND uid=? AND status='pending'",(sid,uid))
            return 'Inscription retirée.' if removed else 'Tu n’étais pas inscrit.'
        if action=='close':
            if uid!=s[1] and not staff: return 'Action réservée à l’organisateur ou au staff.'
            db.execute('UPDATE sessions SET closed=1 WHERE id=?',(sid,))
            return 'Session fermée.'
        return 'Action inconnue.'
