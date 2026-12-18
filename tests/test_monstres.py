"""Monsters-by-zone tests on SYNTHETIC data only (no game data in the repository tests)."""
from contextlib import closing
import json
import pathlib
import re
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from test_encyclopedie import mod as enc, Select
from geonet.encyclopedia import rebirth_monstres as mo
from geonet.encyclopedia import rebirth_objets as ob
from geonet.encyclopedia import rebirth_equipement as eq
from geonet.encyclopedia.rebirth_monstres_data import MonsterDB
from geonet.encyclopedia.rebirth_objets_data import ObjectDB
from geonet.encyclopedia.rebirth_equipement_data import EquipmentDB
from tools.build_monsters_db import build, clean_area

def place(kind, mp, lv, quest=None, fr=None, en=None):
    return dict(type=kind, map=mp, quest=quest, lv=lv, map_name=en, map_name_fr=fr, quest_name=quest and 'Q', quest_name_fr=quest and 'Q')

MONSTERS = [
 dict(n='Test Wolf', n_fr='loup d’essai', bases=['base_e9001', 'base_e9002'], size=1, parts=['Tail'], weak=[[[1, 5], [[50, 50]]]], variants=[
   dict(hp=dict(lv_min=1, hp_min=30, lv_max=20, hp_max=900), places=[place('field', 'f90', [1, 8], None, 'CAVE DE TEST - Salon', 'Test Cave'), place('quest', 'f91', [5, 20], 'qx1', 'Désert d’essai', 'Test Desert')],
        drops=[dict(lv=[1, 5], q=[1, 2], items=[dict(k='itm99_001', n='Test Pelt', n_fr='Peau d’essai', v=30)])]),
   dict(hp=dict(lv_min=30, hp_min=2000, lv_max=40, hp_max=4000), places=[place('boss', 'f91', [30, 40], 'qb1', 'Désert d’essai', 'Test Desert')], drops=[])]),
 dict(n='Kibble', n_fr='miette', bases=['base_e0031'], size=0, parts=[], variants=[dict(hp=None, places=[place('field', 'f02', [1, 10], None, 'Plaine de Balastor', 'Balastor Plain')], drops=[])]),
 dict(n='Nameless', bases=[], variants=[]),
]
ZONE_BALASTOR = {'f02'}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        t = pathlib.Path(self.tmp.name)
        (t / 'm.json').write_text(json.dumps(MONSTERS, ensure_ascii=False), encoding='utf-8')
        self.count = build(t / 'm.json', t / 'mon.db'); self.db = MonsterDB(t / 'mon.db')
        # one object for the drop link; Balastor ids known to the encyclopedia are patched in
        import test_objets
        test_objets.make_source(t) if hasattr(test_objets, 'make_source') else None
        (t / 'items.json').write_text(json.dumps([dict(id='2', k='itm99_001', n='Test Pelt', n_fr='Peau d’essai', c='Materials', price=40, recipe=[], used_in=[])]), encoding='utf-8')
        from tools.build_objects_db import build as build_objects
        build_objects(t / 'items.json', t / 'obj.db')
        for target, name, value in ((mo, 'MB', self.db), (ob, 'OB', ObjectDB(t / 'obj.db')), (eq, 'EQ', EquipmentDB(t / 'none.db'))):
            p = patch.object(target, name, value); p.start(); self.addCleanup(p.stop)
        p = patch.object(enc, 'balastor_items', lambda: set()); p.start(); self.addCleanup(p.stop)
        p = patch.object(enc, 'balastor_monsters', lambda: {'base_e0031', 'f02'}); p.start(); self.addCleanup(p.stop)

    def visible(self, v):
        out = [v.content.title, v.content.description, *[f['name'] + ' ' + f['value'] for f in v.content.fields]]
        for c in v.children:
            for o in getattr(c, 'options', []): out.extend([o.label, o.description])
        return '\n'.join(out)


class DataTests(Base):
    def test_build_skips_incomplete_and_keeps_aliases(self):
        self.assertEqual(self.count, 2)
        self.assertEqual(self.db.creature('base_e9002')['id'], 'base_e9001')

    def test_area_names_are_tidied(self):
        self.assertEqual(clean_area('CAVE DE GIDO '), 'Cave de Gido'); self.assertEqual(clean_area('Sous-Balandor - Salon'), 'Sous-Balandor')
        self.assertEqual(self.db.area('f90')['fr'], 'Cave de Test')

    def test_zones_hp_drops_parts(self):
        zones = {a['map']: a for a in self.db.areas_of('base_e9001')}
        self.assertEqual((zones['f91']['lv_min'], zones['f91']['lv_max'], zones['f91']['boss'], zones['f91']['quest']), (5, 40, 1, 1))
        self.assertEqual(zones['f90']['field'], 1)
        self.assertEqual({k: v for k, v in self.db.hp('base_e9001').items()}, dict(lv_min=1, hp_min=30, lv_max=40, hp_max=4000))
        self.assertEqual([d['item_id'] for d in self.db.drops('base_e9001')], ['itm99_001']); self.assertEqual(self.db.parts('base_e9001'), ['Tail'])
        self.assertEqual([c['id'] for c in self.db.creatures_in('f91')], ['base_e9001'])

    def test_weaknesses_and_raw_values_not_imported(self):
        with closing(sqlite3.connect(pathlib.Path(self.tmp.name) / 'mon.db')) as c:
            dump = '\n'.join(str(r) for t in ('creature', 'variant', 'place', 'drop_item', 'area') for r in c.execute(f'SELECT * FROM {t}'))
            self.assertEqual(c.execute('pragma integrity_check').fetchone()[0], 'ok')
        self.assertNotIn('50, 50', dump)
        with self.db.connect() as c:
            with self.assertRaises(sqlite3.OperationalError): c.execute('delete from creature')


class EncyclopediaTests(Base):
    def test_search_and_resolve_in_all_languages(self):
        for q in ('loup d essai', 'Test Wolf', 'base_e9002'): self.assertEqual([r['id'] for r in enc.resolve_all(q)], ['base_e9001'])
        self.assertEqual({r['kind'] for r in enc.search_all('', 'monster', 1000)}, {'monster', 'creature'})
        self.assertEqual(sorted(r['id'] for r in enc.search_all('', 'zone', 1000) if r['kind'] == 'area'), ['f90', 'f91'])
        self.assertEqual(enc.resolve_all('Désert d essai')[0]['kind'], 'area')

    def test_balastor_monsters_are_not_duplicated(self):
        self.assertEqual([r['id'] for r in enc.search_all('miette', 'monster') if r['id'] == 'base_e0031'].count('base_e0031'), 0)

    def test_monster_page(self):
        text = self.visible(enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='base_e9001'))
        for part in ('Loup d’essai', 'Niveau 1 → 30', 'Niveau 40 → 4000', 'Cave de Test — Niveau 1–8 (terrain)', 'Désert d’essai — Niveau 5–40 (quêtes, boss)', 'Peau d’essai'): self.assertIn(part, text)
        v = enc.EncyclopediaView(None, 1, 'US', mode='detail', key='base_e9001')
        self.assertIn('Test Cave', self.visible(v)); self.assertTrue(any(isinstance(c, Select) for c in v.children))
        self.assertIn('f91', [o.value for c in v.children if isinstance(c, Select) for o in c.options])

    def test_zone_page_lists_monsters_with_levels(self):
        text = self.visible(enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='f91'))
        self.assertIn('Désert d’essai', text); self.assertIn('Loup d’essai — Niveau 5–40', text)

    def test_balastor_zone_page_merges_both_sources(self):
        text = self.visible(enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='f02'))
        self.assertIn('Monstres', text)

    def test_balastor_monster_page_gets_zones(self):
        text = self.visible(enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='base_e0031'))
        self.assertIn('Zones', text)

    def test_no_internal_ids_visible(self):
        for lang in ('FR', 'US', 'JP'):
            for key in ('base_e9001', 'f90', 'f91'):
                self.assertNotRegex(self.visible(enc.EncyclopediaView(None, 1, lang, mode='detail', key=key)), r'base_e\d+|\bf9\d\b|\bq[a-z]\d|itm\d+_\d+')
            for kw in (dict(mode='results', kind='monster'), dict(mode='results', kind='zone')): self.assertTrue(enc.EncyclopediaView(None, 1, lang, **kw).content.title)

    def test_missing_monster_database_keeps_encyclopedia_working(self):
        with patch.object(mo, 'MB', MonsterDB(pathlib.Path(self.tmp.name) / 'nope.db')):
            self.assertEqual({r['kind'] for r in enc.search_all('', 'monster', 1000)} - {'monster'}, set())
            self.assertTrue(enc.EncyclopediaView(None, 1, 'FR', mode='detail', key='base_e0031').content.title)


if __name__ == '__main__':
    unittest.main()
