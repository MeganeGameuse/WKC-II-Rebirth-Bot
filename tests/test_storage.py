import sqlite3
import tempfile
import time
import unittest
from pathlib import Path
from datetime import datetime, timezone

from geonet.core.rebirth_v3_storage import (migrate, backup, save_profile, change_session,
                               session, expire_sessions, parse_departure, toggle_reminder, due_reminders, claim_reminder, finish_reminder)

SCHEMA = '''CREATE TABLE profiles(uid INTEGER PRIMARY KEY,pseudo TEXT,platform TEXT,gr INTEGER);
CREATE TABLE sessions(id INTEGER PRIMARY KEY,owner INTEGER,platform TEXT,activity TEXT,horaire TEXT,capacity INTEGER,closed INTEGER DEFAULT 0);
CREATE TABLE members(sid INTEGER,uid INTEGER,PRIMARY KEY(sid,uid));
CREATE TABLE roadmap(id INTEGER PRIMARY KEY,feature TEXT,status TEXT,proof TEXT);'''

class StorageTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.db.executescript(SCHEMA)
        migrate(self.db)
        self.db.execute('CREATE TABLE rebirth_player_extra(uid INTEGER PRIMARY KEY,game_version TEXT)')
        save_profile(self.db, 1, 'Leader', 'RPCS3', 40, 90, '')
        save_profile(self.db, 2, 'PS3', 'PS3', 40, 90, '')
        save_profile(self.db, 3, 'Low', 'RPCS3', 15, 50, '')
        save_profile(self.db, 4, 'Good', 'RPCS3', 40, 90, '')
        save_profile(self.db, 5, 'Other', 'RPCS3', 50, 90, '')
        with self.db:
            self.db.execute("INSERT INTO sessions VALUES(1,1,'RPCS3','Quest','Test',2,0)")
            self.db.execute('INSERT INTO members VALUES(1,1)')
            self.db.execute('INSERT INTO rebirth_session_meta VALUES(1,?,?,30,?)',(int(time.time())+3600,int(time.time())+7200,'JAP 1.15'))
            self.db.execute("INSERT INTO rebirth_player_extra VALUES(4,'JAP 1.15')")
            self.db.execute("INSERT INTO rebirth_player_extra VALUES(5,'JAP 1.15')")
    def tearDown(self): self.db.close()
    def test_require_profile(self): self.assertIn('profil',change_session(self.db,1,99,'join'))
    def test_platform(self): self.assertIn('incompatible',change_session(self.db,1,2,'join'))
    def test_gr(self): self.assertIn('GR minimum',change_session(self.db,1,3,'join'))
    def test_version(self):
        with self.db: self.db.execute("UPDATE rebirth_player_extra SET game_version='EU' WHERE uid=4")
        self.assertIn('Version',change_session(self.db,1,4,'join'))
    def test_capacity_double_leave(self):
        self.assertEqual(change_session(self.db,1,4,'join'),'Inscription enregistrée.')
        self.assertIn('déjà',change_session(self.db,1,4,'join'))
        self.assertIn('complète',change_session(self.db,1,5,'join'))
        self.assertIn('pas inscrit',change_session(self.db,1,5,'leave'))
        self.assertEqual(change_session(self.db,1,4,'leave'),'Inscription retirée.')
        self.assertEqual(session(self.db,1)[7],1)
    def test_close(self):
        self.assertIn('réservée',change_session(self.db,1,4,'close'))
        self.assertEqual(change_session(self.db,1,1,'close'),'Session fermée.')
        self.assertEqual(change_session(self.db,1,4,'join'),'Session fermée.')
    def test_expire(self):
        self.assertEqual(expire_sessions(self.db, int(time.time())+8000),[1])
        self.assertEqual(expire_sessions(self.db, int(time.time())+8000),[])
        self.assertEqual(session(self.db,1)[6],1)
    def test_migration_idempotence_and_profile_cleanup(self):
        migrate(self.db); migrate(self.db)
        self.assertEqual(session(self.db,1)[7],1)
        with self.db: self.db.execute('DELETE FROM profiles WHERE uid=4')
        self.assertIsNone(self.db.execute('SELECT uid FROM v3_profile_details WHERE uid=4').fetchone())
    def test_legacy_session_expiration(self):
        with self.db: self.db.execute("INSERT INTO sessions VALUES(2,1,'RPCS3','Old','Free text',2,0)")
        migrate(self.db)
        old=self.db.execute('SELECT expires_at FROM rebirth_session_meta WHERE sid=2').fetchone()
        migrate(self.db)
        self.assertEqual(old,self.db.execute('SELECT expires_at FROM rebirth_session_meta WHERE sid=2').fetchone())
    def test_timezones(self):
        now=datetime(2026,12,10,tzinfo=timezone.utc).timestamp()
        paris=parse_departure('2026-12-11 21:00','Europe/Paris',now)
        self.assertEqual(paris,parse_departure('2026-12-12 05:00','Asia/Tokyo',now))
        self.assertEqual(paris,parse_departure(f'<t:{paris}:F>','Europe/Paris',now))
        with self.assertRaises(ValueError): parse_departure('2026-12-01 10:00','Europe/Paris',now)
    def test_reminder_opt_in_and_dedup(self):
        start=int(time.time())+600
        with self.db: self.db.execute('UPDATE rebirth_session_meta SET starts_at=? WHERE sid=1',(start,))
        self.assertIn('Inscris-toi',toggle_reminder(self.db,1,4))
        self.assertEqual(change_session(self.db,1,4,'join'),'Inscription enregistrée.')
        self.assertIn('activé',toggle_reminder(self.db,1,4))
        self.assertEqual(due_reminders(self.db),[(1,4,start)])
        self.assertTrue(claim_reminder(self.db,1,4))
        self.assertFalse(claim_reminder(self.db,1,4))
        finish_reminder(self.db,1,4,'sent')
        self.assertEqual(due_reminders(self.db),[])
    def test_reminder_cancel_on_leave(self):
        start=int(time.time())+600
        with self.db: self.db.execute('UPDATE rebirth_session_meta SET starts_at=? WHERE sid=1',(start,))
        change_session(self.db,1,4,'join'); toggle_reminder(self.db,1,4)
        change_session(self.db,1,4,'leave')
        self.assertEqual(due_reminders(self.db),[])
        self.assertIsNone(self.db.execute('SELECT status FROM rebirth_session_reminders WHERE sid=1 AND uid=4').fetchone())
    def test_rotation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'community.sqlite3'
            dst=sqlite3.connect(path); self.db.backup(dst); dst.close()
            manual=backup(path)
            old=path.parent/'backups'/'community-before-v3-test.sqlite3'; old.touch()
            for i in range(12): backup(path,automatic=True)
            self.assertEqual(len(list((path.parent/'backups').glob('community-auto-*.sqlite3'))),10)
            self.assertTrue(manual.is_file()); self.assertTrue(old.is_file())
    def test_missing_database_no_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'community.sqlite3'
            with self.assertRaises(RuntimeError): backup(path)
            self.assertFalse(path.exists())

if __name__=='__main__': unittest.main()
