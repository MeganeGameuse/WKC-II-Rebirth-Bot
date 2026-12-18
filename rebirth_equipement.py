"""Private FR/EN/JP weapon encyclopedia (`/arme`). Read-only: no public posts, no role or community changes.

Shows names, numeric statistics and recipes only; game description texts are not shipped.
"""
import logging
import sqlite3
import discord
from discord import app_commands
from geonet.encyclopedia.rebirth_equipement_data import EquipmentDB, name, decode
from geonet.localization.rebirth_langues import language_for

DB = EquipmentDB()
LOG = logging.getLogger(__name__)
TYPE_LABELS = {
 'Sword': ('Épée', 'Sword'), 'Shortsword': ('Épée courte', 'Shortsword'), 'Cleaver': ('Coutelas', 'Cleaver'),
 'Longsword': ('Épée longue', 'Longsword'), 'Katana': ('Katana', 'Katana'), 'Axe': ('Hache', 'Axe'),
 'Cudgel': ('Gourdin', 'Cudgel'), 'Spear': ('Lance', 'Spear'), 'Bow': ('Arc', 'Bow'), 'Staff': ('Bâton', 'Staff'),
 'Artifact': ('Arme artéfact', 'Artifact weapon'), 'Other': ('Autre', 'Other')}
TEXT = {
 'FR': dict(title='Armurerie royale', home='Choisis une catégorie, ou tape `/arme nom:`.', weapons='armes', results='Résultats', none='Aucune arme dans le lot actuel.',
            pick='Choisir une arme', cat='Choisir une catégorie', prev='Précédent', next='Suivant', homebtn='Accueil', mine='Ma langue',
            level='Niveau', grade='Grade', atk='ATQ', mag='MAG', weight='Poids', upgrades='Améliorations max', price='Prix', stats='Statistiques',
            damage='Type de dégâts', element='Élément', effects='Effets', bonus='Bonus', recipe='Recette', station='Atelier', cost='Coût', rank='Rang',
            plus='Arme +{n} requise', unlocks='Sert à forger', norecipe='Aucune recette connue pour cette arme.', unavailable='Base d’armes indisponible. Contacter le staff.',
            footer='Données extraites — noms et statistiques, sans textes de description.', raw='Effets, éléments et types de dégâts : libellés d’origine du jeu (anglais).'),
 'US': dict(title='Royal Armory', home='Pick a category, or type `/arme nom:`.', weapons='weapons', results='Results', none='No weapon in the current dataset.',
            pick='Choose a weapon', cat='Choose a category', prev='Previous', next='Next', homebtn='Home', mine='My language',
            level='Level', grade='Grade', atk='ATK', mag='MAG', weight='Weight', upgrades='Max upgrades', price='Price', stats='Statistics',
            damage='Damage type', element='Element', effects='Effects', bonus='Bonus', recipe='Recipe', station='Workshop', cost='Cost', rank='Rank',
            plus='Needs weapon +{n}', unlocks='Used to forge', norecipe='No known recipe for this weapon.', unavailable='Weapon database unavailable. Contact staff.',
            footer='Extracted data — names and statistics, no description texts.', raw='Effects, elements and damage types: original in-game labels.'),
 'JP': dict(title='王立武器庫', home='カテゴリを選ぶか、`/arme nom:` で検索します。', weapons='武器', results='検索結果', none='現在のデータに該当する武器はありません。',
            pick='武器を選択', cat='カテゴリを選択', prev='前へ', next='次へ', homebtn='ホーム', mine='自分の言語',
            level='レベル', grade='グレード', atk='ATK', mag='MAG', weight='重さ', upgrades='最大強化', price='価格', stats='ステータス',
            damage='ダメージ種別', element='属性', effects='効果', bonus='ボーナス', recipe='レシピ', station='作業場', cost='費用', rank='ランク',
            plus='+{n} の武器が必要', unlocks='作成に使用', norecipe='この武器のレシピは不明です。', unavailable='武器データベースを利用できません。スタッフに連絡してください。',
            footer='抽出データ：名称とステータスのみ（説明文なし）。', raw='効果・属性・ダメージ種別はゲーム内の原文（英語）です。'),
}


def tx(lang): return TEXT.get(lang, TEXT['FR'])
def type_label(code, lang): fr, en = TYPE_LABELS.get(code, (code, code)); return fr if lang == 'FR' else en
def esc(s): return discord.utils.escape_markdown(str(s))
def wname(row, lang): return name(row, lang)


def embed(title, desc, lang):
    e = discord.Embed(title=title[:256], description=desc[:4096], colour=0xB0C4DE)
    e.set_footer(text='⚜️ REBIRTH • ' + tx(lang)['footer']); return e


def stat_line(w, t):
    parts = []
    for key, label in (('lv', t['level']), ('gr', t['grade']), ('atk', t['atk']), ('mag', t['mag'])):
        if w.get(key) is not None: parts.append(f'**{label}** {w[key]}')
    return ' • '.join(parts)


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


class WeaponView(discord.ui.View):
    def __init__(self, base, uid, lang, mode='home', query='', wtype=None, key=None, page=0):
        super().__init__(timeout=900)
        self.base, self.uid, self.lang = base, uid, lang
        self.mode, self.query, self.wtype, self.key, self.page = mode, query, wtype, key, page
        self.content = self.render()

    async def interaction_check(self, i):
        if i.user.id != self.uid:
            await i.response.send_message('Access denied / Accès refusé / アクセス不可', ephemeral=True); return False
        return await self.base.tree.interaction_check(i)

    def state(self, **changes):
        args = dict(lang=self.lang, mode=self.mode, query=self.query, wtype=self.wtype, key=self.key, page=self.page)
        args.update(changes)
        return WeaponView(self.base, self.uid, **args)

    async def switch(self, i, **kw):
        try: v = self.state(**kw)
        except (sqlite3.Error, OSError):
            LOG.exception('Equipment database error'); return await i.response.send_message(tx(self.lang)['unavailable'], ephemeral=True)
        await i.response.edit_message(embed=v.content, view=v, allowed_mentions=discord.AllowedMentions.none())

    def btn(self, label, callback, row=2, emoji=None, disabled=False):
        b = discord.ui.Button(label=label, emoji=emoji, row=row, disabled=disabled, style=discord.ButtonStyle.secondary)
        b.callback = callback; self.add_item(b)

    def weapon_select(self, rows):
        t = tx(self.lang)
        if not rows: return
        s = discord.ui.Select(placeholder=t['pick'], row=0, options=[discord.SelectOption(
            label=esc(wname(r, self.lang))[:100], value=r['id'], description=(type_label(r['type'], self.lang) + (f" • {t['level']} {r['lv']}" if r['lv'] is not None else ''))[:100]) for r in rows])
        async def chosen(i): await self.switch(i, mode='detail', key=s.values[0], page=0)
        s.callback = chosen; self.add_item(s)

    def paginate(self, rows):
        t = tx(self.lang); self.page = max(0, min(self.page, max(0, (len(rows) - 1) // 15)))
        start = self.page * 15; chunk = rows[start:start + 15]; self.weapon_select(chunk)
        async def prev(i): await self.switch(i, page=self.page - 1)
        async def nxt(i): await self.switch(i, page=self.page + 1)
        self.btn(t['prev'], prev, disabled=self.page == 0); self.btn(t['next'], nxt, disabled=start + 15 >= len(rows))
        return chunk, f'{self.page + 1}/{max(1, (len(rows) + 14) // 15)}'

    def render(self):
        t = tx(self.lang)
        async def home(i): await self.switch(i, mode='home', key=None, wtype=None, query='', page=0)
        self.btn(t['homebtn'], home, row=3)
        for code, flag in [('FR', '🇫🇷'), ('US', '🇺🇸'), ('JP', '🇯🇵'), ('auto', '🌐')]:
            async def lng(i, code=code): await self.switch(i, lang=language_for(self.base, i) if code == 'auto' else code)
            self.btn(t['mine'] if code == 'auto' else code, lng, row=3, emoji=flag)
        if not DB.available():
            return embed('⚔️ ' + t['title'], t['unavailable'], self.lang)
        if self.mode == 'home':
            e = embed('⚔️ ' + t['title'], t['home'], self.lang)
            types = DB.types()
            e.add_field(name=t['cat'], value='\n'.join(f"• {type_label(c, self.lang)} — {n}" for c, n in types)[:1024] or t['none'], inline=False)
            if types:
                s = discord.ui.Select(placeholder=t['cat'], row=0, options=[discord.SelectOption(label=type_label(c, self.lang), value=c, description=f'{n} {t["weapons"]}') for c, n in types[:25]])
                async def pick(i): await self.switch(i, mode='results', wtype=s.values[0], query='', page=0)
                s.callback = pick; self.add_item(s)
            return e
        if self.mode == 'results':
            rows = DB.search(self.query, self.wtype, limit=1000); chunk, pages = self.paginate(rows)
            title = '🔎 ' + (type_label(self.wtype, self.lang) if self.wtype else t['results'])
            body = t['none'] if not rows else f'{len(rows)} • {pages}\n' + '\n'.join('• ' + esc(wname(r, self.lang)) + (f" — {t['level']} {r['lv']}" if r['lv'] is not None else '') for r in chunk)
            return embed(title, body, self.lang)
        w = DB.weapon(self.key)
        if not w: return embed(t['title'], t['none'], self.lang)
        e = embed('⚔️ ' + wname(w, self.lang), type_label(w['type'], self.lang) + '\n' + stat_line(w, t), self.lang)
        extra = [(t['damage'], decode(w['dmg'])), (t['element'], decode(w['elem'])), (t['effects'], decode(w['eff'])), (t['bonus'], decode(w['bonus']))]
        misc = ' • '.join(x for x in (f"{t['weight']} {w['wt']:g}" if w['wt'] is not None else '', f"{t['upgrades']} +{w['maxup']}" if w['maxup'] else '', f"{t['price']} {w['price']}" if w['price'] else '') if x)
        if misc: e.add_field(name=t['stats'], value=misc, inline=False)
        for label, value in extra:
            if value: e.add_field(name=label, value=esc(value)[:1024], inline=True)
        if any(v for _, v in extra): e.add_field(name='ℹ️', value=t['raw'], inline=False)
        recipes = DB.recipes(w['id'])
        e.add_field(name='🔨 ' + t['recipe'], value=(recipe_lines(recipes, self.lang) or t['norecipe'])[:1024], inline=False)
        chain = DB.used_in(w['id'])
        if chain:
            e.add_field(name='⬆️ ' + t['unlocks'], value='\n'.join('• ' + esc(wname(x, self.lang)) for x in chain)[:1024], inline=False)
            self.weapon_select(chain)
        return e


async def send_weapon(base, i, query='', wtype=None):
    lang = language_for(base, i)
    try:
        rows = DB.resolve(query, wtype) if query.strip() and DB.available() else []
        if len(rows) == 1: v = WeaponView(base, i.user.id, lang, mode='detail', key=rows[0]['id'])
        else: v = WeaponView(base, i.user.id, lang, mode='results' if query or wtype else 'home', query=query, wtype=wtype)
    except (sqlite3.Error, OSError):
        LOG.exception('Equipment unavailable'); return await i.response.send_message(tx(lang)['unavailable'], ephemeral=True)
    await i.response.send_message(embed=v.content, view=v, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())


def install(base):
    async def complete(i: discord.Interaction, current: str):
        if i.guild_id != base.GID or not (i.user.guild_permissions.manage_guild or base.has_any(i.user, [base.MEMBER] + base.MOD + base.PROJECT + [base.ORDER[7]])): return []
        try:
            lang = language_for(base, i)
            return [app_commands.Choice(name=(wname(r, lang) + ' • ' + type_label(r['type'], lang))[:100], value=r['id']) for r in DB.search(current, None, 25)] if DB.available() else []
        except (sqlite3.Error, OSError): return []
    @app_commands.command(name='arme', description='Armurerie : statistiques et recettes / Weapons / 武器')
    @app_commands.autocomplete(nom=complete)
    async def weapon(i: discord.Interaction, nom: str = ''):
        await send_weapon(base, i, nom)
    if base.tree.get_command(weapon.name): LOG.warning('Equipment command conflict: %s', weapon.name)
    else: base.tree.add_command(weapon)
