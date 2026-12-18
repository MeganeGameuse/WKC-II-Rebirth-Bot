"""Weapon cards for the royal encyclopedia (`/encyclopedie`). Pure text helpers: no Discord objects here.

Shows names, numeric statistics and recipes only; game description texts are not shipped.
"""
import re
from geonet.encyclopedia.rebirth_equipement_data import EquipmentDB, name, decode

EQ = EquipmentDB()
TYPE_LABELS = {
 'Sword': ('Épée', 'Sword'), 'Shortsword': ('Épée courte', 'Shortsword'), 'Cleaver': ('Coutelas', 'Cleaver'),
 'Longsword': ('Épée longue', 'Longsword'), 'Katana': ('Katana', 'Katana'), 'Axe': ('Hache', 'Axe'),
 'Cudgel': ('Gourdin', 'Cudgel'), 'Spear': ('Lance', 'Spear'), 'Bow': ('Arc', 'Bow'), 'Staff': ('Bâton', 'Staff'),
 'Artifact': ('Arme artéfact', 'Artifact weapon'), 'Other': ('Autre', 'Other')}
TEXT = {
 'FR': dict(button='Armes', kind='Arme', by_type='Armes par catégorie', weapons='armes', level='Niveau', grade='Grade', atk='ATQ', mag='MAG', weight='Poids',
            upgrades='Améliorations max', price='Prix', stats='Statistiques', damage='Type de dégâts', element='Élément', effects='Effets',
            bonus='Bonus', recipe='Recette', station='Atelier', cost='Coût', rank='Rang', plus='Arme +{n} requise', unlocks='Sert à forger',
            norecipe='Aucune recette connue pour cette arme.', footer='Armes extraites du jeu — noms, statistiques et recettes.',
            raw='Effets, éléments et types de dégâts : libellés d’origine du jeu (anglais).'),
 'US': dict(button='Weapons', kind='Weapon', by_type='Weapons by category', weapons='weapons', level='Level', grade='Grade', atk='ATK', mag='MAG', weight='Weight',
            upgrades='Max upgrades', price='Price', stats='Statistics', damage='Damage type', element='Element', effects='Effects',
            bonus='Bonus', recipe='Recipe', station='Workshop', cost='Cost', rank='Rank', plus='Needs weapon +{n}', unlocks='Used to forge',
            norecipe='No known recipe for this weapon.', footer='Weapons extracted from the game — names, statistics and recipes.',
            raw='Effects, elements and damage types: original in-game labels.'),
 'JP': dict(button='武器', kind='武器', by_type='カテゴリ別の武器', weapons='武器', level='レベル', grade='グレード', atk='ATK', mag='MAG', weight='重さ',
            upgrades='最大強化', price='価格', stats='ステータス', damage='ダメージ種別', element='属性', effects='効果',
            bonus='ボーナス', recipe='レシピ', station='作業場', cost='費用', rank='ランク', plus='+{n} の武器が必要', unlocks='作成に使用',
            norecipe='この武器のレシピは不明です。', footer='ゲームから抽出した武器：名称・ステータス・レシピ。',
            raw='効果・属性・ダメージ種別はゲーム内の原文（英語）です。'),
}


def tx(lang): return TEXT.get(lang, TEXT['FR'])
def type_label(code, lang): fr, en = TYPE_LABELS.get(code, (code, code)); return fr if lang == 'FR' else en
def esc(s): return re.sub(r'([\\*_~|>`])', r'\\\1', str(s))
def wname(row, lang): return name(row, lang)


def available(): return EQ.available()


def tag(rows):
    """Give weapon rows the `kind` used by the encyclopedia lists."""
    return [dict(r, kind='weapon') for r in rows]


def search(query='', wtype=None, limit=25): return tag(EQ.search(query, wtype, limit)) if EQ.available() else []
def resolve(query, wtype=None): return tag(EQ.resolve(query, wtype)) if EQ.available() else []
def weapon(key): return dict(EQ.weapon(key), kind='weapon') if EQ.available() and EQ.weapon(key) else None
def types(): return EQ.types() if EQ.available() else []
def count(): return EQ.stats()['weapons'] if EQ.available() else 0


def recipe_lines(recipes, lang):
    t = tx(lang); out = []
    for r in recipes:
        head = ' • '.join(x for x in (f"{t['station']} : {r['station']}" if r.get('station') else '', f"{t['cost']} : {r['cost']}" if r.get('cost') else '', f"{t['rank']} {r['rank']}" if r.get('rank') else '') if x)
        if head: out.append('__' + esc(head) + '__')
        for m in r['mats']:
            row = {'fr': m['fr'], 'en': m['en'], 'ja': m['ja']}
            extra = ' (' + t['plus'].format(n=m['upgrade']) + ')' if m.get('upgrade') else ''
            out.append(f"• {m['qty'] or 1}× {esc(name(row, lang))}{extra}")
    return '\n'.join(out)


def card(w, lang):
    """Return (title, description, [(field name, value, inline)], forged_weapons, footer) for a weapon row."""
    t = tx(lang)
    stats = ' • '.join(f'**{label}** {w[key]}' for key, label in (('lv', t['level']), ('gr', t['grade']), ('atk', t['atk']), ('mag', t['mag'])) if w.get(key) is not None)
    desc = type_label(w['type'], lang) + ('\n' + stats if stats else '')
    fields = []
    misc = ' • '.join(x for x in (f"{t['weight']} {w['wt']}" if w.get('wt') else '', f"{t['upgrades']} +{w['maxup']}" if w.get('maxup') else '', f"{t['price']} {w['price']}" if w.get('price') else '') if x)
    if misc: fields.append((t['stats'], misc, False))
    extra = [(t['damage'], decode(w['dmg'])), (t['element'], decode(w['elem'])), (t['effects'], decode(w['eff'])), (t['bonus'], decode(w['bonus']))]
    for label, value in extra:
        if value: fields.append((label, esc(value)[:1024], True))
    if any(v for _, v in extra): fields.append(('ℹ️', t['raw'], False))
    fields.append(('🔨 ' + t['recipe'], (recipe_lines(EQ.recipes(w['id']), lang) or t['norecipe'])[:1024], False))
    chain = tag(EQ.used_in(w['id']))
    if chain: fields.append(('⬆️ ' + t['unlocks'], '\n'.join('• ' + esc(wname(x, lang)) for x in chain)[:1024], False))
    return '⚔️ ' + wname(w, lang), desc, fields, chain, t['footer']
