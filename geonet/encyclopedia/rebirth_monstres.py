"""Monster and zone cards for `/encyclopedie` (all monsters by zone). Pure text helpers: no Discord objects here."""
from geonet.encyclopedia.rebirth_monstres_data import MonsterDB
from geonet.encyclopedia import rebirth_objets as objets
from geonet.encyclopedia import rebirth_equipement as weapons
from geonet.encyclopedia.rebirth_equipement import esc

MB = MonsterDB()
TEXT = {
 'FR': dict(zones='Zones', level='Niveau', hp='PV de base', size='Taille', parts='Parties du corps', drops='Butins référencés', field='terrain', quest='quêtes', boss='boss',
            sizes=('Petit', 'Moyen', 'Grand'), more='… et {n} autres', monsters='Monstres', none_zone='Aucun monstre référencé dans cette zone.',
            footer='Monstres extraits du jeu — zones, niveaux, PV et butins référencés.', unknown='Taux et quantités de butin non confirmés.', in_zone='Niveau dans la zone'),
 'US': dict(zones='Areas', level='Level', hp='Base HP', size='Size', parts='Body parts', drops='Referenced drops', field='field', quest='quests', boss='boss',
            sizes=('Small', 'Medium', 'Large'), more='… and {n} more', monsters='Monsters', none_zone='No monster referenced in this area.',
            footer='Monsters extracted from the game — areas, levels, HP and referenced drops.', unknown='Drop rates and quantities are unconfirmed.', in_zone='Level in the area'),
 'JP': dict(zones='エリア', level='レベル', hp='基礎HP', size='サイズ', parts='部位', drops='ドロップ参照', field='フィールド', quest='クエスト', boss='ボス',
            sizes=('小', '中', '大'), more='…ほか{n}件', monsters='モンスター', none_zone='このエリアに登録されたモンスターはありません。',
            footer='ゲームから抽出したモンスター：エリア・レベル・HP・ドロップ参照。', unknown='ドロップ確率・個数は未確認です。', in_zone='エリア内のレベル'),
}


def tx(lang): return TEXT.get(lang, TEXT['FR'])
def available(): return MB.available()


def mname(row, lang):
    value = (row.get('ja') or row.get('en') or row.get('fr')) if lang == 'JP' else (row.get('en') or row.get('fr')) if lang == 'US' else (row.get('fr') or row.get('en'))
    return value[:1].upper() + value[1:] if value else value


def tag(rows, kind): return [dict(r, kind=kind) for r in rows]
def search(query='', limit=25, exclude=()): return tag(MB.search(query, limit, exclude), 'creature') if MB.available() else []
def search_areas(query='', limit=25, exclude=()): return tag(MB.search_areas(query, limit, exclude), 'area') if MB.available() else []
def creature(key):
    r = MB.creature(key) if MB.available() else None
    return dict(r, kind='creature') if r else None
def area(key):
    r = MB.area(key) if MB.available() else None
    return dict(r, kind='area') if r else None
def count(): return MB.count() if MB.available() else (0, 0)


def levels(lo, hi, lang):
    if lo is None: return ''
    return f"{tx(lang)['level']} {lo}" if lo == hi or hi is None else f"{tx(lang)['level']} {lo}–{hi}"


def kinds(row, lang):
    t = tx(lang)
    return ', '.join(t[k] for k in ('field', 'quest', 'boss') if row.get(k))


def zone_fields(creature_id, lang):
    """The 'Zones' embed field of a monster (also appended to Balastor monster pages)."""
    areas = MB.areas_of(creature_id) if MB.available() else []
    if not areas: return []
    t = tx(lang)
    lines = [f"• {esc(mname(a, lang))} — {levels(a['lv_min'], a['lv_max'], lang)}" + (f" ({kinds(a, lang)})" if kinds(a, lang) else '') for a in areas]
    return [('🗺️ ' + t['zones'], '\n'.join(lines)[:1024], False)]


def card(c, lang):
    """(title, description, fields, linked rows for the selector, footer) for a creature row."""
    t = tx(lang)
    bits = []
    if c.get('size') in (0, 1, 2): bits.append(f"{t['size']} : {t['sizes'][c['size']]}")
    fields = []
    hp = MB.hp(c['id'])
    if hp: fields.append(('❤️ ' + t['hp'], f"{t['level']} {hp['lv_min']} → {hp['hp_min']}\n{t['level']} {hp['lv_max']} → {hp['hp_max']}", False))
    fields += zone_fields(c['id'], lang)
    parts = MB.parts(c['id'])
    if parts: fields.append(('🦴 ' + t['parts'], esc(', '.join(parts))[:1024], False))
    drops = MB.drops(c['id'])
    if drops:
        names = [esc(mname(dict(fr=d['fr'], en=d['en']), lang)) for d in drops]
        shown = names[:30]
        body = '\n'.join('• ' + n for n in shown) + (('\n' + t['more'].format(n=len(names) - 30)) if len(names) > 30 else '')
        fields.append((f"💎 {t['drops']} ({len(drops)})", body[:1024], False))
        fields.append(('ℹ️', t['unknown'], False))
    linked = []
    for a in MB.areas_of(c['id']):
        r = area(a['map'])
        if r: linked.append(r)
    for d in drops:
        r = objets.get(d['item_id']) or weapons.weapon(d['item_id'])
        if r and r['id'] not in [x['id'] for x in linked]: linked.append(r)
    return '🐉 ' + mname(c, lang), ' • '.join(bits), fields, linked[:25], t['footer']


def zone_lines(rows, lang):
    """Lines for a zone page: monster name and its levels in the zone."""
    out = []
    for r in rows:
        extra = levels(r.get('lv_min'), r.get('lv_max'), lang)
        out.append('• ' + esc(mname(r, lang)) + (f' — {extra}' if extra else ''))
    return out


def creatures_in(area_id): return tag(MB.creatures_in(area_id), 'creature') if MB.available() else []
