import sqlite3
import unittest
import geonet.community.rebirth_builds_data as d

class BuildTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:'); d.migrate(self.db)
        self.bid=d.create(self.db,1,10,{'title':'Gardien','weapon':'Lance','speciality':'Tank','version':'JAP 1.15'})
    def tearDown(self): self.db.close()
    def test_draft_private(self):
        self.assertIsNone(d.get(self.db,1,20,self.bid)); self.assertEqual(d.listing(self.db,1,20)[3],0)
        self.assertEqual(d.listing(self.db,1,10,'mine')[3],1)
    def test_publish_unpublish(self):
        self.assertTrue(d.visibility(self.db,1,10,self.bid,True)); self.assertEqual(d.get(self.db,1,20,self.bid)['title'],'Gardien')
        self.assertTrue(d.visibility(self.db,1,10,self.bid,False)); self.assertIsNone(d.get(self.db,1,20,self.bid))
    def test_edit_owner_only(self):
        self.assertFalse(d.update(self.db,1,20,self.bid,{'stats':'bad'})); self.assertTrue(d.update(self.db,1,10,self.bid,{'stats':'Défense élevée'}))
        self.assertEqual(d.get(self.db,1,10,self.bid)['stats'],'Défense élevée')
        self.assertFalse(d.visibility(self.db,1,20,self.bid,True)); self.assertFalse(d.delete(self.db,1,20,self.bid))
    def test_favorites(self):
        with self.assertRaises(ValueError): d.toggle_favorite(self.db,1,20,self.bid)
        d.visibility(self.db,1,10,self.bid,True)
        self.assertTrue(d.toggle_favorite(self.db,1,20,self.bid)); self.assertEqual(d.listing(self.db,1,20,'favorites')[3],1)
        self.assertFalse(d.toggle_favorite(self.db,1,20,self.bid)); self.assertEqual(d.listing(self.db,1,20,'favorites')[3],0)
    def test_unpublish_hides_favorites(self):
        d.visibility(self.db,1,10,self.bid,True); d.toggle_favorite(self.db,1,20,self.bid); d.visibility(self.db,1,10,self.bid,False)
        self.assertEqual(d.listing(self.db,1,20,'favorites')[3],0)
    def test_delete_cleanup(self):
        d.visibility(self.db,1,10,self.bid,True); d.toggle_favorite(self.db,1,20,self.bid); self.assertTrue(d.delete(self.db,1,10,self.bid))
        self.assertFalse(d.favorite(self.db,1,20,self.bid)); self.assertIsNone(d.get(self.db,1,10,self.bid))
    def test_scope_and_search(self):
        d.visibility(self.db,1,10,self.bid,True); self.assertIsNone(d.get(self.db,2,10,self.bid))
        self.assertEqual(d.listing(self.db,1,20,query='lance')[3],1); self.assertEqual(d.listing(self.db,1,20,query='arc')[3],0)
    def test_validation(self):
        for fields in ({'title':'','weapon':'Lance'},{'title':'x'*81,'weapon':'Arc'},{'title':'x','weapon':'Arc','owner':'1'}):
            with self.assertRaises(ValueError): d.create(self.db,1,10,fields)
    def test_pagination_limit(self):
        for x in range(d.LIMIT-1): d.create(self.db,1,10,{'title':f'Build {x}','weapon':'Arc'})
        self.assertEqual(len(d.listing(self.db,1,10,'mine')[0]),d.PAGE)
        self.assertEqual(d.listing(self.db,1,10,'mine',page=100)[1],3)
        with self.assertRaises(ValueError): d.create(self.db,1,10,{'title':'trop','weapon':'Arc'})
    def test_additive_migration(self):
        with self.db: self.db.execute('CREATE TABLE legacy(uid INTEGER)'); self.db.execute('INSERT INTO legacy VALUES(99)')
        d.migrate(self.db); self.assertEqual(self.db.execute('SELECT uid FROM legacy').fetchone()[0],99); self.assertTrue(d.owned(self.db,1,10,self.bid))
