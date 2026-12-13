"""SQLite-only helpers for the GeoNet board. No Discord side effects."""

MODES = ('play', 'help', 'need')
TTL = 2 * 3600


def migrate(db):
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_multi_board (
            guild_id INTEGER PRIMARY KEY, channel_id INTEGER NOT NULL,
            message_id INTEGER NOT NULL)''')
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_multi_presence (
            guild_id INTEGER NOT NULL, channel_id INTEGER NOT NULL,
            uid INTEGER NOT NULL, mode TEXT NOT NULL, expires_at INTEGER NOT NULL,
            PRIMARY KEY(guild_id,channel_id,uid))''')


def board_ref(db, gid):
    return db.execute('SELECT channel_id,message_id FROM rebirth_multi_board WHERE guild_id=?', (gid,)).fetchone()


def save_board(db, gid, cid, mid):
    with db:
        db.execute('''INSERT INTO rebirth_multi_board VALUES(?,?,?) ON CONFLICT(guild_id)
            DO UPDATE SET channel_id=excluded.channel_id,message_id=excluded.message_id''', (gid,cid,mid))


def set_presence(db, gid, cid, uid, mode, now):
    if mode is not None and mode not in MODES:
        raise ValueError('Statut inconnu')
    with db:
        if mode is None:
            db.execute('DELETE FROM rebirth_multi_presence WHERE guild_id=? AND channel_id=? AND uid=?', (gid,cid,uid))
        else:
            db.execute('''INSERT INTO rebirth_multi_presence VALUES(?,?,?,?,?)
                ON CONFLICT(guild_id,channel_id,uid) DO UPDATE SET mode=excluded.mode,expires_at=excluded.expires_at''',
                (gid,cid,uid,mode,now+TTL))


def presence(db, gid, cid, now):
    return db.execute('''SELECT uid,mode,expires_at FROM rebirth_multi_presence
        WHERE guild_id=? AND channel_id=? AND expires_at>? ORDER BY expires_at DESC,uid''', (gid,cid,now)).fetchall()


def prune(db, now):
    with db:
        db.execute('DELETE FROM rebirth_multi_presence WHERE expires_at<=?', (now,))


def expeditions(db, cid, now):
    """Only already-published, unexpired sessions in this exact channel.

    Legacy sessions without an announcement are excluded. Pick one message per
    session. An announcement in a different/private channel is never copied.
    """
    return db.execute('''SELECT s.id,s.activity,s.platform,s.capacity,
        (SELECT COUNT(*) FROM members m WHERE m.sid=s.id),
        x.starts_at,x.min_gr,x.game_version,MAX(p.message_id)
        FROM sessions s JOIN v3_session_messages p ON p.session_id=s.id
        JOIN rebirth_session_meta x ON x.sid=s.id
        WHERE p.channel_id=? AND s.closed=0 AND x.expires_at>?
        GROUP BY s.id ORDER BY CASE WHEN x.starts_at>? THEN 0 ELSE 1 END,
        CASE WHEN x.starts_at>? THEN x.starts_at ELSE -x.starts_at END ASC,s.id DESC LIMIT 8''', (cid,now,now,now)).fetchall()
