"""Préférences et traductions éditoriales, sans service externe."""
import hashlib
import json

ROLE_LANG = {1580334422794965012: 'FR', 1580388889674252289: 'US', 1580379465618432222: 'JP'}
LANGS = ('FR', 'US', 'JP')


def migrate_preferences(db):
    columns = {r[1] for r in db.execute('PRAGMA table_info(rebirth_player_extra)')}
    if 'language_explicit' not in columns:
        with db:
            db.execute('ALTER TABLE rebirth_player_extra ADD COLUMN language_explicit INTEGER NOT NULL DEFAULT 0')
            # Les anciennes valeurs FR par défaut ne prouvent pas un choix.
            db.execute("UPDATE rebirth_player_extra SET language_explicit=1 WHERE language IN ('US','JP') OR timezone<>'' OR private=1")


def preferred(db, uid, role_ids=(), locale=''):
    row = db.execute('SELECT language,language_explicit FROM rebirth_player_extra WHERE uid=?', (uid,)).fetchone()
    if row and row[1] and row[0] in LANGS:
        return row[0]
    roles = {ROLE_LANG[r] for r in role_ids if r in ROLE_LANG}
    if len(roles) == 1:
        return next(iter(roles))
    value = getattr(locale, 'value', str(locale)).lower()
    choice = 'JP' if value.startswith('ja') else 'US' if value.startswith('en') else 'FR'
    if roles and choice not in roles:
        return next(lang for lang in LANGS if lang in roles)
    return choice


def migrate(db):
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_post_translations (
            guild_id INTEGER NOT NULL, channel_id INTEGER NOT NULL, message_id INTEGER NOT NULL,
            source_hash TEXT NOT NULL, en_title TEXT NOT NULL, en_body TEXT NOT NULL,
            jp_title TEXT NOT NULL, jp_body TEXT NOT NULL,
            PRIMARY KEY(guild_id,channel_id,message_id))''')


def fingerprint(content, embeds):
    return hashlib.sha256(json.dumps([content, embeds], sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def save(db, key, digest, en_title, en_body, jp_title, jp_body):
    fields = [v.strip() for v in (en_title, en_body, jp_title, jp_body)]
    if any(not v or len(v)>maxlen for v,maxlen in zip(fields,(256,4000,256,4000))):
        raise ValueError('Les quatre champs sont obligatoires (titres : 256 ; textes : 4000 caractères).')
    with db:
        db.execute('''INSERT INTO rebirth_post_translations VALUES(?,?,?,?,?,?,?,?)
        ON CONFLICT(guild_id,channel_id,message_id) DO UPDATE SET
        source_hash=excluded.source_hash,en_title=excluded.en_title,en_body=excluded.en_body,
        jp_title=excluded.jp_title,jp_body=excluded.jp_body''', (*key,digest,*fields))


def get(db,key):
    return db.execute('''SELECT source_hash,en_title,en_body,jp_title,jp_body FROM rebirth_post_translations
        WHERE guild_id=? AND channel_id=? AND message_id=?''',key).fetchone()
