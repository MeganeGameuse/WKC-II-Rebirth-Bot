"""Object encyclopedia tests on SYNTHETIC data only (no game data in the repository tests)."""
from contextlib import closing
import json
import pathlib
import re
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from test_encyclopedie import mod as enc, Select
from geonet.encyclopedia import rebirth_objets as ob
from geonet.encyclopedia import rebirth_equipement as eq
from geonet.encyclopedia import rebirth_monstres as mo
from geonet.encyclopedia.rebirth_monstres_data import MonsterDB
from geonet.encyclopedia.rebirth_objets_data import ObjectDB
from geonet.encyclopedia.rebirth_equipement_data import EquipmentDB
from tools.build_objects_db import build
from tools.build_equipment_db import build as build_weapons

ITEMS = [
 dict(id='1', k='wa99_0001', n='Test Vest', n_fr='Gilet d’essai', c='Armor', s='Body', price=280, d='SECRET', mdl='/data/x.hpk', ic='1,2',
      st=dict(lv=5, gr=1, bonus={'STR': 2}, wt='Light', **{'def': 9}, res=3, elem=[], ares=[['Silence', 2, 'ico_ab_dsil']], maxup=10),
      recipe=[dict(at='Binding Post', qty=1, cost=50, rank=1, mats=[dict(k='itm99_001', item='Test Pelt', item_fr='Peau d’essai', qty=2, upgrade=0),
                                                                     dict(k='ws99_901', item='Test Knife', item_fr='Couteau d’essai', qty=1, upgrade=2)])], used_in=[]),
 dict(id='2', k='itm99_001', n='Test Pelt', n_fr='Peau d’essai', c='Materials', s='Monster Parts', price=40, recipe=[],
      used_in=[dict(k='wa99_0001', n='Test Vest', n_fr='Gilet d’essai'), dict(k='ws99_901', n='Test Knife', n_fr='Couteau d’essai')]),
 dict(id='3', k='itm31_000053', n='Maka Flower', n_fr='Fleur de maka', c='Materials', s='Plants', price=5, recipe=[], used_in=[]),
 dict(id='4@qs2001', k='itm99_777', n='Quest Variant', c='Consumables'),
 dict(id='5', k='itm99_999', n='Test Potion', n_fr='Potion d’essai', c='Consumables', s='Potions', price=10, recipe=[], used_in=[]),
 dict(id='6', k=None, n='No Code', c='Armor'),
]
WEAPONS = [dict(id='9', k='ws99_901', n='Test Knife', n_fr='Couteau d’essai', type='Shortsword', price=1, recipe=[], st=dict(lv=1, atk=2))]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        t = pathlib.Path(self.tmp.name)
        (t / 'items.json').write_text(json.dumps(ITEMS, ensure_ascii=False), encoding='utf-8')
        (t / 'w').mkdir(); (t / 'w' / 'all_weapons.json').write_text(json.dumps(WEAPONS), encoding='utf-8')
        self.count = build(t / 'items.json', t / 'obj.db'); build_weapons(t / 'w', t / 'wp.db')
        self.db = ObjectDB(t / 'obj.db')
        for target, name, value in ((ob, 'OB', self.db), (eq, 'EQ', EquipmentDB(t / 'wp.db'))):
            p = patch.object(target, name, value); p.start(); self.addCleanup(p.stop)
        p = patch.object(enc, 'balastor_items', lambda: {'itm31_000053'}); p.start(); self.addCleanup(p.stop)
        p = patch.object(mo, 'MB', MonsterDB(t / 'no_monsters.db')); p.start(); self.addCleanup(p.stop)


class DataTests(Base):
    def test_build_skips_variants_and_incomplete(self):
        self.assertEqual(self.count, 4); self.assertIsNone(self.db.get('itm99_777'))

    def test_descriptions_models_not_imported(self):
        with closing(sqlite3.connect(pathlib.Path(self.tmp.name) / 'obj.db')) as c:
            dump = '\n'.join(str(r) for t in ('object', 'recipe', 'recipe_mat', 'used_in') for r in c.execute(f'SELECT * FROM {t}'))
        for bad in ('SECRET', '/data/x.hpk', 'ico_'): self.assertNotIn(bad, dump)

    def test_read_only_and_integrity(self):
        with self.db.connect() as c:
            self.assertEqual(c.execute('pragma integrity_check').fetchone()[0], 'ok')
            with self.assertRaises(sqlite3.OperationalError): c.execute('delete from object')

    def test_search_and_stats(self):
        o = self.db.resolve('gilet d essai')[0]
        self.assertEqual((o['id'], o['def'], o['res'], o['wt'], o['bonus'], o['ares']), ('wa99_0001', 9, 3, 'Light', 'STR 2', 'Silence 2'))
        self.assertEqual([x['id'] for x in self.db.search('', 'Consumables')], ['itm99_999'])
        self.assertEqual(self.db.search('', exclude={'itm99_001'})[0]['id'] != 'itm99_001', True)
        self.assertEqual([c for c, _ in self.db.categories()], ['Armor', 'Consumables', 'Materials'])

    def test_recipes_and_uses(self):
        r = self.db.recipes('wa99_0001')[0]
        self.assertEqual([(m['ref_id'], m['qty'], m['upgrade']) for m in r['mats']], [('itm99_001', 2, 0), ('ws99_901', 1, 2)])
        self.assertEqual([u['ref_id'] for u in self.db.used_in('itm99_001')], ['wa99_0001', 'ws99_901'])


class EncyclopediaTests(Base):
    def visible(self, v):
        out = [v.content.title, v.content.description, *[f['name'] + ' ' + f['value'] for f in v.content.fields]]
        for c in v.children:
            for o in getattr(c, 'options', []): out.extend([o.label, o.description])
        return '\n'.join(out)

    def test_search_hides_balastor_duplicates_but_keeps_their_page(self):
        self.assertEqual([r['id'] for r in enc.search_all('maka', 'object')], [])
        self.assertEqual(enc.resolve_all('fleur de maka')[0]['kind'], 'item')
        self.assertEqual({r['kind'] for r in enc.search_all('', 'object', 100)}, {'object'})
        self.assertIn('object', {r['kind'] for r in enc.search_all('', None, 1000)})

    def test_resolve_object_by_name_and_id(self):
        for q in ('Peau d essai', 'Test Pelt', 'itm99_001'): self.assertEqual([r['id'] for r in enc.resolve_all(q)], ['itm99_001'])

    def test_object_cards_all_languages_without_internal_ids(self):
        for lang in ('FR', 'US', 'JP'):
            for o in self.db.search('', limit=100):
                text = self.visible(enc.EncyclopediaView(None, 1, lang, mode='detail', key=o['id']))
                self.assertNotRegex(text, r'\b(wa|ws|itm)\d+_\d+|SECRET|ico_|unk_')
            for kw in (dict(), dict(mode='results', kind='object'), dict(mode='results', kind='object', wtype='Armor')):
                self.assertTrue(enc.EncyclopediaView(None, 1, lang, **kw).content.title)

    def test_armor_card_content_and_links(self):
        v = enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='wa99_0001'); text = self.visible(v)
        for part in ('Gilet d’essai', 'Armures', '**DEF** 9', 'Silence 2', '2× Peau d’essai', 'Arme +2 requise', 'Atelier : Binding Post'): self.assertIn(part, text)
        values = [o.value for c in v.children if isinstance(c, Select) for o in c.options]
        self.assertIn('itm99_001', values); self.assertIn('ws99_901', values)

    def test_material_card_lists_uses_and_navigation(self):
        text = self.visible(enc.EncyclopediaView(None, 1, 'US', mode='detail', key='itm99_001'))
        self.assertIn('Used to craft', text); self.assertIn('Test Vest', text)

    def test_balastor_item_page_gets_object_data(self):
        text = self.visible(enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='itm31_000053'))
        self.assertIn('Prix 5', text)

    def test_home_lists_object_categories(self):
        self.assertEqual([c.label for c in enc.EncyclopediaView(None, 1, 'FR').children if getattr(c, 'emoji', None) == '🎒'], ['Objets du jeu'])
        browser = enc.EncyclopediaView(None, 1, 'FR', mode='results', kind='object')
        self.assertIn('Matériaux', self.visible(browser)); self.assertTrue(any(isinstance(c, Select) for c in browser.children))

    def test_missing_objects_database_keeps_encyclopedia_working(self):
        with patch.object(ob, 'OB', ObjectDB(pathlib.Path(self.tmp.name) / 'nope.db')):
            self.assertNotIn('object', {r['kind'] for r in enc.search_all('', None, 1000)})
            self.assertEqual([c for c in enc.EncyclopediaView(None, 1, 'FR').children if getattr(c, 'emoji', None) == '🎒'], [])
            self.assertIn('Aucun', enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='wa99_0001').content.description)


if __name__ == '__main__':
    unittest.main()
