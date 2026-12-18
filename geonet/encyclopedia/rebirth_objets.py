"""Object cards (armor, accessories, consumables, materials, trade goods…) for `/encyclopedie`. Pure text helpers."""
from geonet.encyclopedia.rebirth_objets_data import ObjectDB
from geonet.encyclopedia.rebirth_equipement_data import decode
from geonet.encyclopedia import rebirth_equipement as weapons
from geonet.encyclopedia.rebirth_equipement import esc

OB = ObjectDB()
CATS = {
 'Armor': ('Armures', 'Armor'), 'Shields': ('Boucliers', 'Shields'), 'Accessories': ('Accessoires', 'Accessories'), 'Consumables': ('Consommables', 'Consumables'),
 'Materials': ('Matériaux', 'Materials'), 'Trade Goods': ('Marchandises', 'Trade goods'), 'Key Items': ('Objets clés', 'Key items'),
 'Artifact Armor': ('Armures artéfacts', 'Artifact armor'), 'Artifact Shields': ('Boucliers artéfacts', 'Artifact shields'),
 'Artifact Accessories': ('Accessoires artéfacts', 'Artifact accessories'), 'Quest Tokens': ('Jetons de quête', 'Quest tokens'),
 'Special Parts': ('Pièces spéciales', 'Special parts'), 'Georama Parts': ('Pièces de Georama', 'Georama parts')}
TEXT = {
 'FR': dict(button='Objets du jeu', kind='Objet', by_cat='Objets par catégorie', items='objets', level='Niveau', grade='Grade', defense='DEF', res='RÉS', weight='Poids', upgrades='Améliorations max',
            price='Prix', stats='Statistiques', element='Élément', resist='Résistances', bonus='Bonus', recipe='Fabrication', station='Atelier', cost='Coût', rank='Rang',
            plus='Arme +{n} requise', used='Sert à fabriquer', category='Catégorie', raw='Éléments, résistances et bonus : libellés d’origine du jeu (anglais).',
            footer='Objets extraits du jeu — noms, statistiques et recettes.', more='… et {n} autres'),
 'US': dict(button='Game objects', kind='Object', by_cat='Objects by category', items='objects', level='Level', grade='Grade', defense='DEF', res='RES', weight='Weight', upgrades='Max upgrades',
            price='Price', stats='Statistics', element='Element', resist='Resistances', bonus='Bonus', recipe='Crafting', station='Workshop', cost='Cost', rank='Rank',
            plus='Needs weapon +{n}', used='Used to craft', category='Category', raw='Elements, resistances and bonuses: original in-game labels.',
            footer='Objects extracted from the game — names, statistics and recipes.', more='… and {n} more'),
 'JP': dict(button='ゲーム内アイテム', kind='アイテム', by_cat='カテゴリ別アイテム', items='アイテム', level='レベル', grade='グレード', defense='DEF', res='RES', weight='重さ', upgrades='最大強化',
            price='価格', stats='ステータス', element='属性', resist='耐性', bonus='ボーナス', recipe='作成', station='作業場', cost='費用', rank='ランク',
            plus='+{n} の武器が必要', used='作成に使用', category='カテゴリ', raw='属性・耐性・ボーナスはゲーム内の原文（英語）です。',
            footer='ゲームから抽出したアイテム：名称・ステータス・レシピ。', more='…ほか{n}件'),
}


def tx(lang): return TEXT.get(lang, TEXT['FR'])
def cat_label(code, lang): fr, en = CATS.get(code, (code, code)); return fr if lang == 'FR' else en
def available(): return OB.available()


def oname(row, lang):
    if lang == 'JP': return row.get('ja') or row.get('en') or row.get('fr')
    if lang == 'US': return row.get('en') or row.get('fr')
    return row.get('fr') or row.get('en')


def tag(rows): return [dict(r, kind='object') for r in rows]
def search(query='', cat=None, limit=25, exclude=()): return tag(OB.search(query, cat, limit, exclude)) if OB.available() else []
def resolve(query, cat=None, exclude=()): return tag(OB.resolve(query, cat, exclude)) if OB.available() else []
def get(key):
    o = OB.get(key) if OB.available() else None
    return dict(o, kind='object') if o else None
def categories(): return OB.categories() if OB.available() else []
def count(): return OB.count() if OB.available() else 0


def link(k, fr, en):
    """Selectable row for an ingredient / crafted item: a weapon, an object, or None if it is in neither database."""
    w = weapons.weapon(k)
    if w: return w
    return get(k)


def recipe_lines(recipes, lang):
    t = tx(lang); out = []
    for r in recipes:
        head = ' • '.join(x for x in (f"{t['station']} : {r['station']}" if r.get('station') else '', f"{t['cost']} : {r['cost']}" if r.get('cost') else '', f"{t['rank']} {r['rank']}" if r.get('rank') else '') if x)
        if head: out.append('__' + esc(head) + '__')
        for m in r['mats']:
            extra = ' (' + t['plus'].format(n=m['upgrade']) + ')' if m.get('upgrade') else ''
            out.append(f"• {m['qty'] or 1}× {esc(oname(dict(fr=m['fr'], en=m['en']), lang))}{extra}")
    return '\n'.join(out)


def fields_for(o, lang):
    """Embed fields for an object row (also appended to Balastor item pages)."""
    t = tx(lang); fields = []
    stat = ' • '.join(f'**{label}** {o[key]}' for key, label in (('lv', t['level']), ('gr', t['grade']), ('def', t['defense']), ('res', t['res'])) if o.get(key) is not None)
    misc = ' • '.join(x for x in (f"{t['weight']} {o['wt']}" if o.get('wt') else '', f"{t['upgrades']} +{o['maxup']}" if o.get('maxup') else '', f"{t['price']} {o['price']}" if o.get('price') else '') if x)
    if stat or misc: fields.append((t['stats'], '\n'.join(x for x in (stat, misc) if x), False))
    extra = [(t['bonus'], decode(o.get('bonus'))), (t['element'], decode(o.get('elem'))), (t['resist'], decode(o.get('ares')))]
    for label, value in extra:
        if value: fields.append((label, esc(value)[:1024], True))
    if any(v for _, v in extra): fields.append(('ℹ️', t['raw'], False))
    rec = recipe_lines(OB.recipes(o['id']), lang)
    if rec: fields.append(('🔨 ' + t['recipe'], rec[:1024], False))
    return fields


def card(o, lang, limit=15):
    """Return (title, description, fields, linked rows for the selector, footer) for an object row."""
    t = tx(lang)
    sub = f" • {o['sub']}" if o.get('sub') else ''
    desc = cat_label(o['cat'], lang) + sub
    fields = fields_for(o, lang)
    linked = []
    for m in (r for rec in OB.recipes(o['id']) for r in rec['mats']):
        row = link(m['ref_id'], m['fr'], m['en'])
        if row and row['id'] != o['id'] and row['id'] not in [x['id'] for x in linked]: linked.append(row)
    uses = OB.used_in(o['id'])
    if uses:
        names = [esc(oname(dict(fr=u['fr'], en=u['en']), lang)) for u in uses[:limit]]
        body = '\n'.join('• ' + n for n in names) + (('\n' + t['more'].format(n=len(uses) - limit)) if len(uses) > limit else '')
        fields.append(('⬆️ ' + t['used'], body[:1024], False))
        for u in uses[:limit]:
            row = link(u['ref_id'], u['fr'], u['en'])
            if row and row['id'] not in [x['id'] for x in linked]: linked.append(row)
    return '🎒 ' + oname(o, lang), desc, fields, linked[:25], t['footer']
