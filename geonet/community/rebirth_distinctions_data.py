"""Virtual achievements. No Discord API, role changes or gameplay claims."""
from datetime import datetime, timezone
from geonet.support.rebirth_dons_data import public_badge

# Automatic distinctions reflect the current recorded evidence, not lifetime claims.
AUTO = (
    ('aventurier', '📜', 'Aventurier de Balandor', 'Créer sa fiche RPG', 'profile', 1),
    ('artisan', '🗡️', 'Artisan de GeoNet', 'Publier un build dans les Archives royales', 'builds', 1),
    ('savoir', '📚', 'Gardien du savoir', 'Avoir 5 builds publics', 'builds', 5),
    ('rassembleur', '⚔️', 'Rassembleur de Balandor', 'Publier une annonce d’expédition', 'sessions', 1),
    ('capitaine', '🧭', 'Capitaine des aventuriers', 'Publier 5 annonces d’expédition', 'sessions', 5),
)
MANUAL = {
    'pionnier': ('🏅', 'Pionnier de Rebirth', 'Participation aux débuts du projet'),
    'mentor': ('🤝', 'Mentor de GeoNet', 'Entraide réellement constatée'),
    'dragon': ('🐉', 'Chasseur de dragons', 'Exploit en jeu vérifié par le staff'),
    'veteran': ('⚔️', 'Chevalier vétéran', 'Expérience et contribution reconnues'),
    'testeur': ('🧪', 'Explorateur de Rebirth', 'Participation validée aux bêta-tests'),
    'pilier': ('💎', 'Pilier de Rebirth', 'Contribution remarquable à la communauté'),
    'protecteur': ('🛡️', 'Protecteur de Balandor', 'Assistance communautaire reconnue'),
    'legende': ('👑', 'Légende de GeoNet', 'Distinction exceptionnelle du staff'),
}


def migrate(db):
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_distinctions (
            guild_id INTEGER NOT NULL, uid INTEGER NOT NULL, code TEXT NOT NULL,
            awarded_by INTEGER NOT NULL, reason TEXT NOT NULL, awarded_at TEXT NOT NULL,
            PRIMARY KEY(guild_id,uid,code))''')
        db.execute('''CREATE TRIGGER IF NOT EXISTS rebirth_distinctions_profile_cleanup
            AFTER DELETE ON profiles BEGIN DELETE FROM rebirth_distinctions WHERE uid=OLD.uid; END''')


def has_profile(db, uid):
    return bool(db.execute('SELECT 1 FROM profiles WHERE uid=?', (uid,)).fetchone())


def progress(db, gid, uid, channel_id=None):
    builds = db.execute('SELECT COUNT(*) FROM rebirth_builds WHERE guild_id=? AND owner=? AND public=1', (gid,uid)).fetchone()[0]
    sessions = 0
    if channel_id is not None:
        sessions = db.execute('''SELECT COUNT(DISTINCT s.id) FROM sessions s
            JOIN v3_session_messages m ON m.session_id=s.id
            WHERE s.owner=? AND m.channel_id=?''', (uid,channel_id)).fetchone()[0]
    return {'profile':int(has_profile(db,uid)), 'builds':builds, 'sessions':sessions}


def manual_awards(db, gid, uid):
    return {code:(reason,at) for code,reason,at in db.execute('''SELECT code,reason,awarded_at
            FROM rebirth_distinctions WHERE guild_id=? AND uid=?''',(gid,uid)) if code in MANUAL}


def grant(db, gid, uid, code, actor, reason):
    if code not in MANUAL: raise ValueError('Distinction manuelle inconnue.')
    reason=reason.strip()
    if not reason or len(reason)>300: raise ValueError('Motif obligatoire (1–300 caractères).')
    if not has_profile(db,uid): raise ValueError('Le joueur doit créer son profil.')
    with db:
        return db.execute('''INSERT OR IGNORE INTO rebirth_distinctions VALUES(?,?,?,?,?,?)''',
            (gid,uid,code,actor,reason,datetime.now(timezone.utc).isoformat())).rowcount==1


def revoke(db, gid, uid, code):
    if code not in MANUAL: raise ValueError('Distinction manuelle inconnue.')
    with db:
        return db.execute('DELETE FROM rebirth_distinctions WHERE guild_id=? AND uid=? AND code=?',(gid,uid,code)).rowcount==1


def earned(db,gid,uid,channel_id=None):
    if not has_profile(db,uid): return []
    p=progress(db,gid,uid,channel_id)
    result=[(emoji,name) for code,emoji,name,description,metric,goal in AUTO if p[metric]>=goal]
    awarded=manual_awards(db,gid,uid)
    result.extend((emoji,name) for code,(emoji,name,_) in MANUAL.items() if code in awarded)
    if public_badge(db,gid,uid): result.append(("💎", "Bienfaiteur de Rebirth"))
    return result
