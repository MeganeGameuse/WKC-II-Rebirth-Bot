import sqlite3
import unittest
import geonet.community.rebirth_distinctions_data as d
import geonet.community.rebirth_builds_data as b
import geonet.core.rebirth_v3_storage as s


class DistinctionTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.executescript('''CREATE TABLE profiles(uid INTEGER PRIMARY KEY,pseudo TEXT,platform TEXT,gr INTEGER);
          CREATE TABLE sessions(id INTEGER PRIMARY KEY,owner INTEGER,platform TEXT,activity TEXT,horaire TEXT,capacity INTEGER,closed INTEGER DEFAULT 0);
          CREATE TABLE members(sid INTEGER,uid INTEGER,PRIMARY KEY(sid,uid));
          CREATE TABLE roadmap(id INTEGER PRIMARY KEY,feature TEXT,status TEXT,proof TEXT);
          INSERT INTO profiles VALUES(10,'A','RPCS3',35); INSERT INTO profiles VALUES(20,'B','PS3',20);''')
        s.migrate(self.db); b.migrate(self.db); d.migrate(self.db)
    def tearDown(self): self.db.close()
    def names(self,gid=1,uid=10,channel=100): return {n for _,n in d.earned(self.db,gid,uid,channel)}
    def build(self,gid=1,uid=10,public=True):
        bid=b.create(self.db,gid,uid,{'title':'Gardien','weapon':'Lance'}); b.visibility(self.db,gid,uid,bid,public); return bid
    def test_existing_profile(self):
        self.assertEqual(self.names(),{'Aventurier de Balandor'}); self.assertEqual(self.names(uid=99),set())
    def test_only_public_builds(self):
        bid=self.build(public=False); self.assertNotIn('Artisan de GeoNet',self.names()); b.visibility(self.db,1,10,bid,True)
        self.assertIn('Artisan de GeoNet',self.names()); b.visibility(self.db,1,10,bid,False); self.assertNotIn('Artisan de GeoNet',self.names())
    def test_five_builds(self):
        for _ in range(5): self.build()
        self.assertIn('Gardien du savoir',self.names()); self.assertNotIn('Gardien du savoir',self.names(uid=20))
    def test_build_guild_scope(self):
        self.build(gid=2); self.assertNotIn('Artisan de GeoNet',self.names()); self.assertIn('Artisan de GeoNet',self.names(gid=2))
    def test_only_published_sessions_and_channel(self):
        with self.db:
            self.db.execute("INSERT INTO sessions VALUES(1,10,'RPCS3','test','now',6,0)")
            self.db.execute("INSERT INTO sessions VALUES(2,10,'RPCS3','test','now',6,1)")
            self.db.execute('INSERT INTO v3_session_messages VALUES(1001,1,200)')
        self.assertNotIn('Rassembleur de Balandor',self.names()); self.assertNotIn('Rassembleur de Balandor',self.names(channel=None))
        self.assertIn('Rassembleur de Balandor',self.names(channel=200))
        with self.db: self.db.execute('INSERT INTO v3_session_messages VALUES(1002,1,200)')
        self.assertEqual(d.progress(self.db,1,10,200)['sessions'],1)
    def test_manual_grant_idempotent(self):
        self.assertTrue(d.grant(self.db,1,10,'mentor',90,'Entraide constatée')); self.assertFalse(d.grant(self.db,1,10,'mentor',91,'Autre'))
        self.assertEqual(d.manual_awards(self.db,1,10)['mentor'][0],'Entraide constatée'); self.assertIn('Mentor de GeoNet',self.names())
    def test_manual_revoke_and_scope(self):
        d.grant(self.db,1,10,'pionnier',90,'Historique'); self.assertFalse(d.revoke(self.db,2,10,'pionnier'))
        self.assertTrue(d.revoke(self.db,1,10,'pionnier')); self.assertFalse(d.revoke(self.db,1,10,'pionnier'))
        self.assertNotIn('Pionnier de Rebirth',self.names())
    def test_manual_validation(self):
        for uid,code,reason in [(99,'mentor','x'),(10,'aventurier','x'),(10,'mentor',' '),(10,'mentor','x'*301)]:
            with self.assertRaises(ValueError): d.grant(self.db,1,uid,code,90,reason)
    def test_delete_profile_cleans_manual(self):
        d.grant(self.db,1,10,'mentor',90,'x'); self.db.execute('DELETE FROM profiles WHERE uid=10'); self.db.commit()
        self.assertEqual(d.manual_awards(self.db,1,10),{}); self.assertEqual(self.names(),set())
    def test_migration_idempotent(self):
        d.grant(self.db,1,10,'testeur',90,'Validé'); self.build(); d.migrate(self.db)
        self.assertIn('Explorateur de Rebirth',self.names()); self.assertIn('Artisan de GeoNet',self.names())
