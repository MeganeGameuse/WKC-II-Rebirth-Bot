"""Weapon encyclopedia tests on SYNTHETIC data only (no game data in the repository tests)."""
from contextlib import closing
import importlib.util
import json
import pathlib
import re
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from test_encyclopedie import mod as enc, Select
from geonet.encyclopedia.rebirth_equipement_data import EquipmentDB, name, decode
from tools.build_equipment_db import build

from geonet.encyclopedia import rebirth_equipement as eq
from geonet.encyclopedia import rebirth_objets as ob
from geonet.encyclopedia import rebirth_monstres as mo
from geonet.encyclopedia.rebirth_monstres_data import MonsterDB
from geonet.encyclopedia.rebirth_objets_data import ObjectDB

WEAPONS = {
 'shortsword.json': [
  dict(id='1', k='ws04_901', n='Test Knife', n_fr='Couteau d’essai', type='Shortsword', lv=1, gr=1, atk=10, mag=2, wt=1.5, maxup=3, price=100,
       bonus=None, elem=None, dmg='Slash', eff=None, recipe=[], d='SECRET DESCRIPTION', d_fr='TEXTE SECRET'),
  dict(id='2', k='ws04_902', n='Test Blade', n_fr='Lame d’essai', type='Shortsword', lv=5, gr=2, atk=30, mag=4, wt=2.0, maxup=5, price=900,
       bonus='STR+2', elem='Fire', dmg='Thrust', eff='Poison', d='SECRET', recipe=[dict(at='Binding Post', qty=1, cost=500, rank=2, cond=None, mats=[
         dict(k='itm99_001', item='Test Ore', item_fr='Minerai d’essai', qty=2, upgrade=0),
         dict(k='ws04_901', item='Test Knife', item_fr='Couteau d’essai', qty=1, upgrade=3),
         dict(k=None, item='Mystery', item_fr='Mystère', qty=1, upgrade=0)])]),
  dict(id='3', k=None, n='No Code', type='Shortsword')],
 'bow.json': [dict(id='4', k='ws23_901', n='Test Bow', n_fr='Arc d’essai', n_ja='テスト弓', type='Bow', lv=2, gr=1, atk=12, mag=0, wt=1.0, maxup=0, price=0, recipe=[])],
}
MATERIALS = [dict(k='itm99_001', n='Test Ore', n_fr='Minerai d’essai', c='Materials', s='Ores')]


def make_source(path):
    path = pathlib.Path(path); path.mkdir(parents=True, exist_ok=True)
    for fname, rows in WEAPONS.items(): (path / fname).write_text(json.dumps(rows, ensure_ascii=False), encoding='utf-8')
    (path / 'materials.json').write_text(json.dumps(MATERIALS, ensure_ascii=False), encoding='utf-8')
    (path / 'index.json').write_text('{}', encoding='utf-8')


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        make_source(pathlib.Path(self.tmp.name) / 'src')
        self.path = pathlib.Path(self.tmp.name) / 'eq.db'
        self.count = build(pathlib.Path(self.tmp.name) / 'src', self.path)
        self.db = EquipmentDB(self.path)
        p = patch.object(eq, 'EQ', self.db); p.start(); self.addCleanup(p.stop)
        p = patch.object(ob, 'OB', ObjectDB(pathlib.Path(self.tmp.name) / 'no_objects.db')); p.start(); self.addCleanup(p.stop)
        p = patch.object(mo, 'MB', MonsterDB(pathlib.Path(self.tmp.name) / 'no_monsters.db')); p.start(); self.addCleanup(p.stop)


class DataTests(Base):
    def test_build_counts_and_skips_incomplete(self):
        self.assertEqual(self.count, 3); self.assertEqual(self.db.stats(), dict(weapons=3, recipes=1))

    def test_descriptions_not_imported(self):
        with closing(sqlite3.connect(self.path)) as c:
            dump = '\n'.join(str(r) for t in ('weapon', 'material', 'recipe', 'recipe_mat') for r in c.execute(f'SELECT * FROM {t}'))
        self.assertNotIn('SECRET', dump)

    def test_read_only_and_integrity(self):
        with self.db.connect() as c:
            self.assertEqual(c.execute('pragma integrity_check').fetchone()[0], 'ok'); self.assertEqual(c.execute('pragma foreign_key_check').fetchall(), [])
            with self.assertRaises(sqlite3.OperationalError): c.execute('delete from weapon')

    def test_deterministic_build(self):
        other = pathlib.Path(self.tmp.name) / 'eq2.db'; build(pathlib.Path(self.tmp.name) / 'src', other)
        def dump(p):
            with closing(sqlite3.connect(p)) as c: return [r for t in ('weapon', 'material', 'recipe', 'recipe_mat') for r in c.execute(f'SELECT * FROM {t} ORDER BY 1,2')]
        self.assertEqual(dump(self.path), dump(other))

    def test_search_accents_and_languages(self):
        for q in ('lame d essai', 'Test Blade', 'ws04_902'):
            self.assertEqual(self.db.resolve(q)[0]['id'], 'ws04_902')
        self.assertEqual(self.db.resolve('テスト弓')[0]['id'], 'ws23_901')
        self.assertEqual([w['id'] for w in self.db.search('', 'Bow')], ['ws23_901']); self.assertEqual(self.db.search('inconnu_xyz'), [])

    def test_recipe_and_chain(self):
        r = self.db.recipes('ws04_902')[0]
        self.assertEqual([(m['en'], m['qty'], m['upgrade'], bool(m['is_weapon'])) for m in r['mats'][:2]], [('Test Ore', 2, 0, False), ('Test Knife', 1, 3, True)])
        self.assertEqual(r['mats'][2]['fr'], 'Mystère')
        self.assertEqual([w['id'] for w in self.db.used_in('ws04_901')], ['ws04_902'])

    def test_names_fallback(self):
        w = self.db.weapon('ws04_902'); self.assertEqual(name(w, 'JP'), 'Test Blade'); self.assertEqual(name(w, 'FR'), 'Lame d’essai')
        self.assertEqual(name(self.db.weapon('ws23_901'), 'JP'), 'テスト弓')
        self.assertEqual(decode('["a","b"]'), 'a, b'); self.assertEqual(decode(None), '')

    def test_missing_db(self):
        self.assertFalse(EquipmentDB(pathlib.Path(self.tmp.name) / 'nope.db').available())


class NestedFormatTests(unittest.TestCase):
    """The real extractor JSON nests statistics under `st` and elements/effects as [name, level, icon] lists."""
    def test_all_weapons_only_and_nested_stats(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = pathlib.Path(tmp); (src / 'all_weapons.json').write_text(json.dumps([
                dict(id='9', k='ws04_950', n='Nested', n_fr='Imbriquée', type='Shortsword', price=450, d='SECRET', recipe=[],
                     st=dict(lv=12, gr=0, atk=20, mag=10, wt='Light', maxup=5, bonus={'STR': 1}, elem=[['Fire', 2, 'ico_attr_f']],
                             dmg={'Slash': 1}, eff=[['Poison', 'ico_ab_poi']]))]), encoding='utf-8')
            db = pathlib.Path(tmp) / 'n.db'; self.assertEqual(build(src, db), 1)
            w = EquipmentDB(db).weapon('ws04_950')
        self.assertEqual((w['lv'], w['atk'], w['wt'], w['elem'], w['dmg'], w['eff'], w['bonus']), (12, 20, 'Light', 'Fire 2', 'Slash 1', 'Poison', 'STR 1'))
        self.assertNotIn('ico_', str(w))


class EncyclopediaIntegrationTests(Base):
    def visible(self, v):
        out = [v.content.title, v.content.description, *[f['name'] + ' ' + f['value'] for f in v.content.fields]]
        for c in v.children:
            for o in getattr(c, 'options', []): out.extend([o.label, o.description])
        return '\n'.join(out)

    def test_search_all_mixes_weapons_and_balastor(self):
        self.assertEqual([r['id'] for r in enc.search_all('lame d essai')], ['ws04_902'])
        self.assertEqual({r['kind'] for r in enc.search_all('', None, 1000)}, {'monster', 'item', 'zone', 'weapon'})
        self.assertEqual({r['kind'] for r in enc.search_all('', 'weapon')}, {'weapon'})
        self.assertEqual({r['kind'] for r in enc.search_all('', 'item', 1000)}, {'item'})
        self.assertEqual([r['id'] for r in enc.search_all('', 'weapon', 1000, 'Bow')], ['ws23_901'])
        self.assertEqual(len(enc.search_all('', None, 25)), 25)

    def test_balastor_search_unchanged(self):
        self.assertEqual(enc.resolve_all('Giant Vespid')[0]['id'], 'base_e0042')
        self.assertEqual(enc.resolve_all('fleur de maka')[0]['id'], 'itm31_000053')

    def test_resolve_weapon_by_name_and_id(self):
        for q in ('Arc d essai', 'テスト弓', 'ws23_901', 'Test Bow'):
            self.assertEqual([r['id'] for r in enc.resolve_all(q)], ['ws23_901'])

    def test_every_weapon_view_all_languages_without_internal_ids(self):
        for lang in ('FR', 'US', 'JP'):
            for w in self.db.search('', limit=100):
                v = enc.EncyclopediaView(None, 1, lang, mode='detail', key=w['id'])
                self.assertNotRegex(self.visible(v), r'\bws\d+_\d+|\bitm\d+_\d+|SECRET|ico_')
            for kw in (dict(), dict(mode='results', kind='weapon'), dict(mode='results', kind='weapon', wtype='Shortsword'), dict(mode='results', query='essai')):
                self.assertTrue(enc.EncyclopediaView(None, 1, lang, **kw).content.title)

    def test_home_lists_weapon_categories(self):
        v = enc.EncyclopediaView(None, 1, 'FR')
        self.assertEqual([c.label for c in v.children if getattr(c, 'emoji', None) == '⚔️'], ['Armes'])
        browser = enc.EncyclopediaView(None, 1, 'FR', mode='results', kind='weapon')
        self.assertIn('Épée courte', self.visible(browser)); self.assertTrue(any(isinstance(c, Select) for c in browser.children))
        self.assertEqual([c.label for c in enc.EncyclopediaView(None, 1, 'US').children if getattr(c, 'emoji', None) == '⚔️'], ['Weapons'])

    def test_detail_content(self):
        text = self.visible(enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='ws04_902'))
        for part in ('Lame d’essai', 'Épée courte', '2× Minerai d’essai', 'Arme +3 requise', 'Atelier : Binding Post'): self.assertIn(part, text)
        self.assertIn('Needs weapon +3', self.visible(enc.EncyclopediaView(None, 1, 'US', mode='detail', key='ws04_902')))

    def test_chain_selector_language_and_category_state(self):
        v = enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='ws04_901')
        self.assertTrue(any(isinstance(c, Select) and c.options[0].value == 'ws04_902' for c in v.children))
        self.assertEqual(v.state(lang='US').content.title, '⚔️ Test Knife')
        r = enc.EncyclopediaView(None, 1, 'FR', mode='results', kind='weapon', wtype='Bow')
        self.assertEqual(r.state(lang='US').wtype, 'Bow')

    def test_missing_equipment_database_keeps_encyclopedia_working(self):
        with patch.object(eq, 'EQ', EquipmentDB(pathlib.Path(self.tmp.name) / 'nope.db')):
            self.assertEqual({r['kind'] for r in enc.search_all('', None, 1000)}, {'monster', 'item', 'zone'})
            self.assertEqual([c for c in enc.EncyclopediaView(None, 1, 'FR').children if getattr(c, 'emoji', None) == '⚔️'], [])
            self.assertIn('Aucun', enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='ws04_902').content.description)


if __name__ == '__main__':
    unittest.main()
