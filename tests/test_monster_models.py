import sys, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from geonet.encyclopedia import rebirth_monster_models as mm
from geonet.encyclopedia import rebirth_monstres as mo
import tests.test_encyclopedie as te

mod = te.mod


class GroupNames(unittest.TestCase):
    def test_families(self):
        self.assertEqual(mm.group_names(['Noix A', 'Noix B', 'Noix C', 'Potion', 'Potion Ⅱ', 'Éclat de Vent'], '+ {n}', 'FR'), 'Noix ×3 · Potion ×2 · Éclat de Vent')
        self.assertEqual(mm.group_names(['Red Carnation', 'White Carnation'], '+ {n}', 'US'), 'Carnation ×2')
        self.assertEqual(mm.group_names(['A', 'B', 'C', 'D', 'E', 'F', 'G'], '+ {n}', 'JP'), 'A · B · C · D · E · F · G')
        self.assertIn('+ 2', mm.group_names(list('ABCDEFGH'), '+ {n}', 'JP'))


@unittest.skipUnless(mo.available() and mm.has('base_e0030'), 'monster data or picture absent')
class ModelPage(unittest.TestCase):
    def test_layouts_all_languages(self):
        for lang in ('FR', 'US', 'JP'):
            for layout in ('mobile', 'pc', 'big', 'full'):
                v = mod.EncyclopediaView(None, 1, lang, mode='detail', key='base_e0030', layout=layout)
                e = v.content
                self.assertTrue(e.title)
                if layout == 'full':
                    self.assertIsNone(v.model_id)
                    self.assertFalse(hasattr(e, 'thumbnail') or hasattr(e, 'image') and e.image)
                else:
                    self.assertEqual(v.model_id, 'base_e0030')
                    self.assertEqual(len(v.files()), 1)
                    self.assertTrue(hasattr(e, 'image' if layout == 'big' else 'thumbnail'))
                self.assertTrue(v.children)

    def test_pc_has_inline_columns(self):
        e = mod.EncyclopediaView(None, 1, 'FR', mode='detail', key='base_e0030', layout='pc').content
        self.assertTrue(all(f['inline'] for f in e.fields) and len(e.fields) == 2)
        e = mod.EncyclopediaView(None, 1, 'FR', mode='detail', key='base_e0030', layout='mobile').content
        self.assertFalse(any(f['inline'] for f in e.fields))

    def test_monster_without_picture_unchanged(self):
        with patch.object(mm, 'has', return_value=False):
            v = mod.EncyclopediaView(None, 1, 'FR', mode='detail', key='base_e0030')
            self.assertIsNone(v.model_id)

    def test_leaving_page_resets_layout(self):
        v = mod.EncyclopediaView(None, 1, 'FR', mode='detail', key='base_e0030', layout='big')
        self.assertEqual(v.state(key='other').layout, 'mobile')


@unittest.skipUnless(mo.available(), 'monster data absent')
class EveryPicture(unittest.TestCase):
    def test_each_picture_belongs_to_a_monster(self):
        for f in sorted(mm.DIR.glob('*.png')):
            self.assertIsNotNone(mo.creature(f.stem), f.name)

    def test_each_picture_renders_in_every_layout(self):
        for f in sorted(mm.DIR.glob('*.png')):
            for layout in ('mobile', 'pc', 'big'):
                v = mod.EncyclopediaView(None, 1, 'FR', mode='detail', key=f.stem, layout=layout)
                self.assertEqual(v.model_id, f.stem)


if __name__ == '__main__':
    unittest.main()
