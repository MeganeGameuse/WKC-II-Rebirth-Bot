from collections import Counter
from contextlib import closing
import importlib.util
import pathlib
import sqlite3
import sys
import tempfile
import types
import unittest
from unittest.mock import patch
from geonet.encyclopedia.rebirth_encyclopedie_data import GameDB, name
from tools.build_game_db import build
ROOT=pathlib.Path(__file__).resolve().parents[1]

def database_snapshot(path):
    """Compare logical contents, not SQLite version-dependent page bytes."""
    with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as c:
        integrity = c.execute('PRAGMA integrity_check').fetchall()
        foreign_keys = c.execute('PRAGMA foreign_key_check').fetchall()
        if integrity != [('ok',)] or foreign_keys:
            raise AssertionError((integrity, foreign_keys))
        schema = c.execute('SELECT type, name, tbl_name, sql FROM sqlite_master ORDER BY type, name').fetchall()
        rows = {}
        for kind, table, _, _ in schema:
            if kind == 'table':
                identifier = '"' + table.replace('"', '""') + '"'
                rows[table] = Counter(c.execute('SELECT * FROM ' + identifier))
        return schema, rows, c.execute('PRAGMA user_version').fetchone(), c.execute('PRAGMA application_id').fetchone()

class DataTests(unittest.TestCase):
    def setUp(self):self.db=GameDB()
    def test_counts(self):self.assertEqual(self.db.stats(),dict(monsters=8,items=94,groups=27,hp=570,drops=162,tables=7))
    def test_integrity(self):
        with self.db.connect() as c:
            self.assertEqual(c.execute('pragma integrity_check').fetchone()[0],'ok');self.assertEqual(c.execute('pragma foreign_key_check').fetchall(),[])
            with self.assertRaises(sqlite3.OperationalError):c.execute('delete from entity')
    def test_search_three_languages(self):
        for query in ('vespide geante','Giant Vespid','ジャイアントビー','base_e0042'):
            self.assertEqual(self.db.resolve(query)[0]['id'],'base_e0042')
    def test_item_three_languages(self):
        for q in ('fleur de maka','Maka Flower','マカの花'):self.assertEqual(self.db.resolve(q)[0]['id'],'itm31_000053')
    def test_sources_scope(self):
        rows=self.db.item_sources('itm31_000053');self.assertEqual([(x['id'],x['table_id'],x['context'],x['definitions']) for x in rows],[('base_e0031','DF1DE540','scenario',6)])
    def test_hp(self):
        self.assertEqual([self.db.hp('base_e0042',v)[0]['base_hp'] for v in (2,5,7)],[41,60,66]);self.assertEqual(self.db.hp('base_e901',1),[])
    def test_kibble_variants(self):
        self.assertEqual({x['profile_id'] for x in self.db.hp('base_e0031',5)},{'40856996','7DE54026'});self.assertEqual({x['table_id'] for x in self.db.groups('base_e0031')},{'7B53BF16','DF1DE540'})
    def test_local(self):self.assertEqual({x['context'] for x in self.db.groups('base_e912')},{'local'})
    def test_empty_unknown_and_filter(self):
        self.assertEqual(self.db.search('maka','monster'),[]);self.assertEqual(self.db.search('inconnu_xyz'),[]);self.assertEqual(len(self.db.search('', 'item',25)),25)
    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp)/'fresh.db';self.assertEqual(build(ROOT/'data'/'sources'/'balastor',path),94);self.assertEqual(GameDB(path).stats(),self.db.stats());self.assertEqual(database_snapshot(path),database_snapshot(self.db.path))
    def test_rebuild_portable_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp)/'layout.db'
            path.write_bytes(self.db.path.read_bytes())
            with closing(sqlite3.connect(path)) as c:
                c.execute('PRAGMA page_size=8192')
                c.execute('VACUUM')
            self.assertNotEqual(path.read_bytes(), self.db.path.read_bytes())
            self.assertEqual(database_snapshot(path), database_snapshot(self.db.path))
            with closing(sqlite3.connect(path)) as c:
                c.execute("UPDATE entity SET fr=fr||'!' WHERE id='base_e0042'")
                c.commit()
            self.assertNotEqual(database_snapshot(path), database_snapshot(self.db.path))
    def test_names(self):
        r=self.db.entity('base_e0042');self.assertEqual(name(r,'JP'),'ジャイアントビー');self.assertEqual(name(r,'US'),'Giant Vespid')

# Lightweight Discord interface double: validates component row capacity, embed field sizes,
# rendering for every entity/language and the localized private state. Does not connect to Discord.
class Embed:
    def __init__(self,**kw):self.__dict__.update(kw);self.fields=[];assert len(self.title)<=256 and len(self.description)<=4096
    def set_footer(self,**kw):self.footer=kw
    def set_thumbnail(self,**kw):self.thumbnail=kw
    def set_image(self,**kw):self.image=kw
    def add_field(self,**kw):assert 0<len(kw['value'])<=1024 and len(kw['name'])<=256;self.fields.append(kw)
class Component:
    def __init__(self,**kw):self.__dict__.update(kw)
class Select(Component):pass
class View:
    def __init__(self,timeout=None):self.children=[]
    def add_item(self,x):
        assert 0<=x.row<=4
        if isinstance(x,Select):assert 1<=len(x.options)<=25
        total=sum(5 if isinstance(y,Select) else 1 for y in self.children+[x] if y.row==x.row);assert total<=5
        self.children.append(x)
ns=types.SimpleNamespace
fake=ns(File=lambda fp,filename=None:ns(filename=filename),Embed=Embed,ui=ns(View=View,Button=Component,Select=Select),SelectOption=Component,ButtonStyle=ns(secondary=2),utils=ns(escape_markdown=lambda s:s),app_commands=ns())
with patch.dict(sys.modules,{'discord':fake,'geonet.localization.rebirth_langues':ns(language_for=lambda b,i:'JP')}):
    spec=importlib.util.spec_from_file_location('encyclopedia_ui_test',ROOT/'geonet/encyclopedia/rebirth_encyclopedie.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class UITests(unittest.TestCase):
    def test_every_entity_language(self):
        for lang in ('FR','US','JP'):
            for r in mod.DB.search('',limit=1000):
                v=mod.EncyclopediaView(None,1,lang,mode='detail',key=r['id']);self.assertTrue(v.content.title)
    def test_home_and_pagination(self):
        for lang in ('FR','US','JP'):
            mod.EncyclopediaView(None,1,lang)
            v=mod.EncyclopediaView(None,1,lang,mode='results',kind='item',page=6);self.assertEqual(v.page,6)
            self.assertEqual(len(v.children[-3].options) if isinstance(v.children[-3],Select) else 0,4)
    def test_preserve_hp_language_switch(self):
        v=mod.EncyclopediaView(None,1,'FR',mode='detail',key='base_e0042',level=5);j=v.state(lang='JP');self.assertEqual(j.level,5);self.assertTrue(any('60' in x['value'] for x in j.content.fields))
    def test_empty(self):
        v=mod.EncyclopediaView(None,1,'US',mode='results',query='xyz_not_found');self.assertIn('No results',v.content.description)
