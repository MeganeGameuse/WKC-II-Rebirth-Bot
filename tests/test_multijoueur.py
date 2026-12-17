import sqlite3
import unittest
from geonet.core.rebirth_v3_storage import migrate
import geonet.community.rebirth_multijoueur_data as center

SCHEMA = '''CREATE TABLE profiles(uid INTEGER PRIMARY KEY,pseudo TEXT,platform TEXT,gr INTEGER);
CREATE TABLE sessions(id INTEGER PRIMARY KEY,owner INTEGER,platform TEXT,activity TEXT,horaire TEXT,capacity INTEGER,closed INTEGER DEFAULT 0);
CREATE TABLE members(sid INTEGER,uid INTEGER,PRIMARY KEY(sid,uid));
CREATE TABLE roadmap(id INTEGER PRIMARY KEY,feature TEXT,status TEXT,proof TEXT);'''

class CenterTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:'); self.db.executescript(SCHEMA)
        migrate(self.db); center.migrate(self.db)
        self.now=2000000000
    def tearDown(self): self.db.close()
    def add_session(self,sid,cid=10,starts=None,expires=None,closed=0):
        with self.db:
            self.db.execute('INSERT INTO sessions VALUES(?,?,?,?,?,?,?)',(sid,1,'RPCS3',f'Quest {sid}','',4,closed))
            self.db.execute('INSERT INTO members VALUES(?,1)',(sid,))
            self.db.execute('INSERT INTO rebirth_session_meta VALUES(?,?,?,?,?)',(sid,self.now+100 if starts is None else starts,self.now+800 if expires is None else expires,31,'JAP 1.15'))
            if cid is not None:
                self.db.execute('INSERT INTO v3_session_messages VALUES(?,?,?)',(100+sid,sid,cid))
    def test_migration_idempotence(self):
        center.save_board(self.db,1,10,20); center.migrate(self.db)
        self.assertEqual(center.board_ref(self.db,1),(10,20))
    def test_reference_replace(self):
        center.save_board(self.db,1,10,20); center.save_board(self.db,1,10,21)
        self.assertEqual(center.board_ref(self.db,1),(10,21)); self.assertIsNone(center.board_ref(self.db,2))
    def test_presence_lifetime(self):
        center.set_presence(self.db,1,10,3,'play',self.now)
        self.assertEqual(center.presence(self.db,1,10,self.now),[(3,'play',self.now+7200)])
        self.assertEqual(center.presence(self.db,1,10,self.now+7200),[])
        center.prune(self.db,self.now+7200)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM rebirth_multi_presence').fetchone()[0],0)
    def test_change_and_remove(self):
        center.set_presence(self.db,1,10,3,'play',self.now)
        center.set_presence(self.db,1,10,3,'help',self.now+10)
        self.assertEqual(center.presence(self.db,1,10,self.now),[(3,'help',self.now+7210)])
        center.set_presence(self.db,1,10,3,None,self.now)
        self.assertEqual(center.presence(self.db,1,10,self.now),[])
    def test_scope_and_invalid_mode(self):
        center.set_presence(self.db,1,10,3,'need',self.now)
        self.assertEqual(center.presence(self.db,2,10,self.now),[])
        self.assertEqual(center.presence(self.db,1,11,self.now),[])
        with self.assertRaises(ValueError): center.set_presence(self.db,1,10,3,'unexpected',self.now)
    def test_only_same_channel_and_open(self):
        self.add_session(1); self.add_session(2,cid=11); self.add_session(3,cid=None)
        self.add_session(4,closed=1); self.add_session(5,expires=self.now)
        self.assertEqual([x[0] for x in center.expeditions(self.db,10,self.now)],[1])
    def test_live_counts_and_duplicate_announcements(self):
        self.add_session(1)
        with self.db:
            self.db.execute('INSERT INTO members VALUES(1,2)')
            self.db.execute('INSERT INTO v3_session_messages VALUES(200,1,10)')
        rows=center.expeditions(self.db,10,self.now)
        self.assertEqual(len(rows),1); self.assertEqual(rows[0][4],2); self.assertEqual(rows[0][8],200)
    def test_order_and_limit(self):
        self.add_session(1,starts=self.now-10)
        for n in range(2,12): self.add_session(n,starts=self.now+n)
        self.assertEqual([r[0] for r in center.expeditions(self.db,10,self.now)],list(range(2,10)))

if __name__ == '__main__': unittest.main()
