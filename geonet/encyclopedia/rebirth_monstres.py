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


def compact(c, lang, layout):
    """Short card for monsters that have a model picture. layout 'mobile': description + one-line fields; 'pc': two inline columns;
    'big': title/size/HP only. Returns (title, description, fields, linked rows, footer)."""
    from geonet.encyclopedia import rebirth_monster_models as mm
    t, m = tx(lang), mm.tx(lang)
    title, _, _, linked, footer = card(c, lang)
    lines = []
    if c.get('size') in (0, 1, 2): lines.append(f"📏 {m['size']} : **{t['sizes'][c['size']]}**")
    hp = MB.hp(c['id'])
    if hp:
        if layout == 'pc':
            lines += [f"❤️ **{m['hp']}** · {m['level']} {hp['lv_min']} → **{hp['hp_min']:,}**".replace(',', ' '), f"{m['level']} {hp['lv_max']} → **{hp['hp_max']:,}**".replace(',', ' ')]
        else:
            lines.append(f"❤️ {hp['hp_min']:,} → **{hp['hp_max']:,}** {m['hp']}".replace(',', ' '))
    fields = []
    if layout == 'big':
        return title + ' — ' + m['model'], '\n'.join(lines), fields, linked, footer
    areas = MB.areas_of(c['id'])
    drops = MB.drops(c['id'])
    zone_names = [esc(mname(a, lang)) for a in areas]
    loot = [esc(mname(dict(fr=d['fr'], en=d['en']), lang)) for d in drops if not (d['en'] or '').startswith('Quest Item Slot')]
    if layout == 'pc':
        if zone_names:
            body = '\n'.join(f"{esc(mname(a, lang))} ({levels(a['lv_min'], a['lv_max'], lang).replace(t['level'] + ' ', '')})" for a in areas[:4])
            if len(areas) > 4: body += '\n' + m['more'].format(n=len(areas) - 4)
            fields.append(('🗺️ ' + t['zones'], body[:1024], True))
        if loot:
            body = '\n'.join(loot[:4]) + (('\n' + m['more'].format(n=len(loot) - 4)) if len(loot) > 4 else '')
            fields.append((f"💎 {m['loot']} ({len(loot)})", body[:1024], True))
    else:
        if zone_names:
            fields.append(('🗺️ ' + t['zones'], (', '.join(zone_names[:4]) + (' ' + m['more'].format(n=len(zone_names) - 4) if len(zone_names) > 4 else ''))[:1024], False))
        if loot:
            fields.append((f"💎 {m['loot']} ({len(loot)})", mm.group_names(loot, m['more'], lang)[:1024], False))
    return title, '\n'.join(lines), fields, linked, footer
