"""Private FR/EN/JP encyclopedia. No public posts, no role or community data changes."""
import logging
import sqlite3
import discord
from discord import app_commands
from geonet.encyclopedia.rebirth_encyclopedie_data import GameDB, name
from geonet.localization.rebirth_langues import language_for
from geonet.encyclopedia.rebirth_encyclopedie_data import normalize
from geonet.encyclopedia import rebirth_equipement as weapons
from geonet.encyclopedia import rebirth_objets as objets
from geonet.encyclopedia import rebirth_monstres as monstres
from geonet.encyclopedia import rebirth_monster_models as models

DB=GameDB()
LOG=logging.getLogger(__name__)
TEXT={
 'FR':('Encyclopédie royale','Monstres','Objets référencés','Zone','Recherche','Aucun résultat dans le lot actuel.','Données extraites — apparition en jeu non confirmée.','BLUS30784 01.01 / BCJS30042 01.15 : trois payloads comparés identiques.','Plaine de Balastor','Groupes de scénario définis','Groupes locaux définis','PV de base par profil','Niveau','Butins référencés','Sources possibles dans les tables','Scénario qs1001','Définition locale','Aucun PV pour ce niveau dans ce lot.','Valeurs brutes : taux et quantités non interprétés.','Choisir une fiche','Précédent','Suivant','Accueil','Ma langue','Niveaux couverts','Niveaux de profil, pas niveaux de rencontre.','Base indisponible. Contacter le staff.','Résultats','Entrées','Monstres et objets : lot Balastor, données partielles. Armes : statistiques et recettes extraites du jeu.'),
 'US':('Royal Encyclopedia','Monsters','Referenced items','Area','Search','No results in the current dataset.','Extracted data — in-game activation unconfirmed.','BLUS30784 01.01 / BCJS30042 01.15: three compared payloads match.','Balastor Plain','Defined scenario groups','Defined map-local groups','Base HP by profile','Level','Referenced drops','Possible sources in the tables','Scenario qs1001','Map-local definition','No HP data for this level in this dataset.','Raw drop values: rates and quantities not interpreted.','Choose an entry','Previous','Next','Home','My language','Covered levels','Profile levels, not encounter levels.','Database unavailable. Contact staff.','Results','Entries','Monsters and items: Balastor batch, partial data. Weapons: statistics and recipes extracted from the game.'),
 'JP':('王立百科事典','モンスター','参照アイテム','エリア','検索','現在のデータに該当する結果はありません。','抽出データ：ゲーム内での出現条件は未確認です。','BLUS30784 01.01 / BCJS30042 01.15：比較した3つのデータは一致。','Balastor Plain（f02）','シナリオグループ定義','マップ固有グループ定義','プロファイル別の基礎HP','レベル','ドロップ参照','テーブル上の入手候補','シナリオ qs1001','マップ固有定義','このレベルのHPデータはありません。','ドロップの生データ：確率・個数としての解釈は未確定です。','項目を選択','前へ','次へ','ホーム','自分の言語','収録レベル','プロファイルのレベルであり、出現レベルではありません。','データベースを利用できません。スタッフに連絡してください。','検索結果','項目','モンスターとアイテム：バラストール分（部分データ）。武器：ゲームから抽出したステータスとレシピ。')}


def tx(lang): return TEXT.get(lang,TEXT['FR'])

# Player-facing labels. Internal identifiers remain in select values and the database.
DISPLAY = {
 'FR': dict(kinds=('Monstre','Objet','Zone','Arme'), zone='Plaine de Balastor', version='BLUS30784 1.01 / BCJS30042 1.15 — données comparées identiques pour ce lot.', scenario='Scénario', local='Carte (conditions à confirmer)', partial='certains groupes', hp='PV de base', covered='Niveaux couverts par les profils', variants='Selon le profil', caveat='PV de profil : le niveau réel de rencontre peut différer.', drops='Butins référencés', sources='Sources référencées', unknown='Taux et quantités de butin non confirmés.', missing='Aucun PV disponible à ce niveau.'),
 'US': dict(kinds=('Monster','Item','Area','Weapon'), zone='Balastor Plain', version='BLUS30784 1.01 / BCJS30042 1.15 — matching data for this dataset.', scenario='Scenario', local='Map (activation unconfirmed)', partial='some groups', hp='Base HP', covered='Levels covered by profiles', variants='Depending on profile', caveat='Profile HP: actual encounter level may differ.', drops='Referenced drops', sources='Referenced sources', unknown='Drop rates and quantities are unconfirmed.', missing='No HP data at this level.'),
 'JP': dict(kinds=('モンスター','アイテム','エリア','武器'), zone='Balastor Plain', version='BLUS30784 1.01 / BCJS30042 1.15 — このデータセットの比較結果は一致。', scenario='シナリオ', local='マップ（出現条件未確認）', partial='一部のグループ', hp='基礎HP', covered='プロファイルの収録レベル', variants='プロファイルによる', caveat='プロファイルのHP：実際の出現レベルとは異なる場合があります。', drops='ドロップ参照', sources='参照されている入手候補', unknown='ドロップ確率・個数は未確認です。', missing='このレベルのHPデータはありません。'),
}

def display(lang): return DISPLAY.get(lang, DISPLAY['FR'])

def display_name(row,lang):
    if row['kind']=='weapon': value=weapons.wname(row,lang)
    elif row['kind']=='object': value=objets.oname(row,lang)
    elif row['kind'] in ('creature','area'): value=monstres.mname(row,lang)
    else: value=display(lang)['zone'] if row['kind']=='zone' else name(row,lang)
    return value[:1].upper()+value[1:]

def category(row,lang):
    if row['kind']=='weapon': return weapons.type_label(row['type'],lang)
    if row['kind']=='object': return objets.cat_label(row['cat'],lang)
    if row['kind'] in ('creature','area'): return display(lang)['kinds'][0 if row['kind']=='creature' else 2]
    return display(lang)['kinds'][('monster','item','zone').index(row['kind'])]

_BAL=[]
def balastor_items():
    """Codes of the Balastor items: those keep their own page (drops), enriched with the object data."""
    if not _BAL: _BAL.append({r['id'] for r in DB.search('','item',1000)})
    return _BAL[0]

def list_detail(row,lang,in_category):
    """Line suffix in result lists: category name, or level/stat once the list is already filtered by category."""
    if in_category and row['kind'] in ('weapon','object'):
        w=weapons.tx(lang) if row['kind']=='weapon' else objets.tx(lang)
        bits=[f"{w['level']} {row['lv']}"] if row.get('lv') is not None else []
        if row['kind']=='weapon' and row.get('atk') is not None: bits.append(f"{w['atk']} {row['atk']}")
        if row['kind']=='object' and row.get('def') is not None: bits.append(f"{w['defense']} {row['def']}")
        if bits: return ' • '.join(bits)
    return category(row,lang)

_BALM=[]
def balastor_monsters():
    """Balastor monsters and zone keep their own pages; the full monster database only completes them."""
    if not _BALM: _BALM.append({r['id'] for r in DB.search('','monster',1000)}|{r['id'] for r in DB.search('','zone',1000)})
    return _BALM[0]

def search_all(query='',kind=None,limit=1000,wtype=None):
    """Monsters/items/zone from the Balastor database plus weapons from the equipment database."""
    if kind=='weapon': return weapons.search(query,wtype,limit)
    if kind=='object': return objets.search(query,wtype,limit,balastor_items())
    found=DB.search(query,kind,limit)
    if kind=='monster': found+=monstres.search(query,limit,{x for x in balastor_monsters()})
    if kind=='zone': found+=monstres.search_areas(query,limit,balastor_monsters())
    if kind is None:
        extra=(monstres.search(query,limit,balastor_monsters())+monstres.search_areas(query,limit,balastor_monsters())
               +weapons.search(query,wtype,limit)+objets.search(query,wtype,limit,balastor_items()))
        found=found[:max(0,limit-min(len(extra),max(1,limit//2)))]+extra
    return found[:limit]

def resolve_all(query,kind=None):
    rows=[]
    if kind not in ('weapon','object'): rows+=DB.resolve(query,kind)
    if kind in (None,'weapon'): rows+=weapons.resolve(query)
    if kind in (None,'object'): rows+=objets.resolve(query,None,balastor_items())
    if kind in (None,'monster','zone'):
        known=monstres.creature(query) or monstres.area(query)       # id or alias code
        rows+=[known] if known and known['id'] not in balastor_monsters() else []
        rows+=[r for r in monstres.search(query,5000,balastor_monsters())+monstres.search_areas(query,5000,balastor_monsters())
               if r['id'] not in [x['id'] for x in rows]]
    exact=[r for r in rows if r['id']==query or normalize(query) in [normalize(display_name(r,l)) for l in ('FR','US','JP')]]
    return exact or rows

def context_label(context, count, total, lang):
    d=display(lang)
    return d['scenario' if context=='scenario' else 'local'] + (f" ({d['partial']})" if count<total else '')

def drop_contexts(groups, tables, lang):
    labels=[]
    for context in ('scenario','local'):
        relevant=[g for g in groups if g['context']==context]
        count=sum(g['table_id'] in tables for g in relevant)
        if count: labels.append(context_label(context,count,len(relevant),lang))
    return ' / '.join(labels)

def hp_text(hp,level,lang):
    d=display(lang)
    if level is not None:
        values=sorted({x['base_hp'] for x in hp})
        if not values: return d['missing']
        return (d['variants']+' : ' if len(values)>1 else '')+' / '.join(str(v) for v in values)
    ranges={}
    for x in hp: ranges.setdefault(x['profile_id'],[]).append(x['level'])
    # Distinct coverage only; never imply that two identical ranges are distinct encounter levels.
    return ' / '.join(f'{a}–{b}' for a,b in sorted({(min(v),max(v)) for v in ranges.values()})) or d['missing']


def esc(s): return discord.utils.escape_markdown(str(s))

def embed(title,desc,lang):
    e=discord.Embed(title=title[:256],description=desc[:4096],colour=0xD4AF37)
    e.set_footer(text='⚜️ REBIRTH • '+tx(lang)[6]);return e


class EncyclopediaView(discord.ui.View):
    def __init__(self,base,uid,lang,mode='home',query='',kind=None,key=None,level=None,page=0,wtype=None,layout='mobile'):
        super().__init__(timeout=900)
        self.base,self.uid,self.lang=base,uid,lang
        self.mode,self.query,self.kind,self.key,self.level,self.page,self.wtype=mode,query,kind,key,level,page,wtype
        self.layout=layout
        self.photo=None
        self.model_id=None
        self.content=self.render()

    async def interaction_check(self,i):
        if i.user.id!=self.uid:
            await i.response.send_message('Access denied / Accès refusé / アクセス不可',ephemeral=True);return False
        return await self.base.tree.interaction_check(i)

    def state(self,**changes):
        args=dict(lang=self.lang,mode=self.mode,query=self.query,kind=self.kind,key=self.key,level=self.level,page=self.page,wtype=self.wtype,layout=self.layout)
        if changes.get('key',self.key)!=self.key: changes.setdefault('layout','mobile')   # big/full views do not follow to another page
        args.update(changes)
        return EncyclopediaView(self.base,self.uid,**args)

    async def switch(self,i,**kw):
        try: v=self.state(**kw)
        except (sqlite3.Error,OSError):
            LOG.exception('Encyclopedia database error');return await i.response.send_message(tx(self.lang)[26],ephemeral=True)
        await i.response.edit_message(embed=v.content,view=v,attachments=v.files(),allowed_mentions=discord.AllowedMentions.none())

    def files(self):
        if self.model_id:return [models.attachment(self.model_id)]
        if not self.photo:return []
        from geonet.encyclopedia.rebirth_monster_photos import attachment
        return [attachment(self.photo[0],self.photo[1])]

    def btn(self,label,callback,row=2,emoji=None,disabled=False):
        b=discord.ui.Button(label=label,emoji=emoji,row=row,disabled=disabled,style=discord.ButtonStyle.secondary)
        b.callback=callback;self.add_item(b)

    def model_creature(self):
        """id of the monster of this page when a model picture exists for it (else None)."""
        if self.mode!='detail' or not self.key or self.level is not None or not monstres.available():return None   # a requested level needs the full card (HP at that level)
        c=monstres.creature(self.key)
        return c['id'] if c and models.has(c['id']) else None

    def back_to_card(self):
        cid=self.model_creature()
        if cid:
            async def card(i):await self.switch(i,layout='mobile')
            self.btn(models.tx(self.lang)['back'],card,row=1,emoji='🖼️')

    def model_page(self,cid):
        """Compact monster page with its 3D model picture: thumbnail (mobile/pc layouts) or large picture (big)."""
        m=models.tx(self.lang);c=monstres.creature(cid)
        title,desc,fields,chain,footer=monstres.compact(c,self.lang,self.layout)
        e=embed(title,desc,self.lang);e.set_footer(text='⚜️ REBIRTH • '+footer)
        for n,v,inline in fields:e.add_field(name=n,value=v,inline=inline)
        self.model_id=cid
        if self.layout=='big':e.set_image(url='attachment://modele.png')
        else:e.set_thumbnail(url='attachment://modele.png')
        if self.layout=='big':
            async def back(i):await self.switch(i,layout='mobile')
            self.btn(m['back'],back,row=1,emoji='🔙')
        else:
            self.select_entries(chain)
            async def big(i):await self.switch(i,layout='big')
            self.btn(m['enlarge'],big,row=1,emoji='🖼️')
            other='pc' if self.layout=='mobile' else 'mobile'
            async def toggle(i):await self.switch(i,layout=other)
            self.btn(m['pc' if other=='pc' else 'mobile'],toggle,row=1,emoji='🖥️' if other=='pc' else '📱')
            async def full(i):await self.switch(i,layout='full')
            self.btn(m['full'],full,row=1,emoji='📋')
        return e

    def select_entries(self,rows):
        t=tx(self.lang)
        if not rows:return
        s=discord.ui.Select(placeholder=t[19],row=0,options=[discord.SelectOption(label=display_name(r,self.lang)[:100],value=r['id'],description=category(r,self.lang),emoji={'monster':'🐉','creature':'🐉','item':'💎','zone':'🗺️','area':'🗺️','weapon':'⚔️','object':'🎒'}[r['kind']]) for r in rows])
        async def chosen(i): await self.switch(i,mode='detail',key=s.values[0],page=0,level=self.level if self.mode=='results' else None)
        s.callback=chosen;self.add_item(s)

    def paginate(self,rows):
        t=tx(self.lang);size=25 if self.kind in ('weapon','object','monster','zone') else 15   # 25 = Discord's select limit
        self.page=max(0,min(self.page,max(0,(len(rows)-1)//size)))
        start=self.page*size; chunk=rows[start:start+size];self.select_entries(chunk)
        async def prev(i):await self.switch(i,page=self.page-1)
        async def nxt(i):await self.switch(i,page=self.page+1)
        self.btn(t[20],prev,disabled=self.page==0);self.btn(t[21],nxt,disabled=start+size>=len(rows))
        return chunk,f'{self.page+1}/{max(1,(len(rows)+size-1)//size)}'

    def area_page(self,a):
        """Zone page: monsters met in the zone (Balastor monsters first), with their levels there; paginated."""
        d=display(self.lang)
        here={x['id']:x for x in monstres.creatures_in(a['id'])}
        bal=DB.search('','monster',limit=1000) if a['id']=='f02' else []
        rows=bal+[x for x in here.values() if x['id'] not in balastor_monsters()]
        chunk,pages=self.paginate(rows)
        e=embed('🗺️ '+(d['zone'] if a['id']=='f02' else monstres.mname(a,self.lang)),d['version'] if a['id']=='f02' else '\u200b',self.lang)
        lines=[]
        for x in chunk:
            found=monstres.MB.creature(x['id']) if monstres.available() else None
            info=here.get(found['id']) if found else None
            lines.append(monstres.zone_lines([dict(x,**{k:info.get(k) for k in ('lv_min','lv_max','boss')})],self.lang)[0] if info else '• '+esc(display_name(x,self.lang)))
        e.add_field(name=f"{monstres.tx(self.lang)['monsters']} ({len(rows)}) • {pages}",value=('\n'.join(lines) or monstres.tx(self.lang)['none_zone'])[:1024],inline=False)
        return e

    def render(self):
        t=tx(self.lang);d=display(self.lang)
        async def home(i): await self.switch(i,mode='home',key=None,level=None,page=0,query='',kind=None,wtype=None)
        self.btn(t[22],home,row=3)
        for code,flag in [('FR','🇫🇷'),('US','🇺🇸'),('JP','🇯🇵'),('auto','🌐')]:
            async def lng(i,code=code):await self.switch(i,lang=language_for(self.base,i) if code=='auto' else code)
            self.btn(t[23] if code=='auto' else code,lng,row=3,emoji=flag)
        if self.mode=='home':
            st=DB.stats();e=embed('📖 '+t[0],d['version']+'\n'+t[29],self.lang)
            e.add_field(name=d['zone'],value=f"{st['monsters']} {t[1]} • {st['items']} {t[2]}",inline=False)
            extra=[]
            if weapons.available():extra.append(f"⚔️ {weapons.count()} {weapons.tx(self.lang)['weapons']}")
            if objets.available():extra.append(f"🎒 {objets.count()} {objets.tx(self.lang)['items']}")
            if extra:e.add_field(name='📚',value=' • '.join(extra),inline=False)
            buttons=[('monster',t[1],'🐉'),('item',t[2],'💎'),('zone',t[3],'🗺️')]
            if weapons.available():buttons.append(('weapon',weapons.tx(self.lang)['button'],'⚔️'))
            if objets.available():buttons.append(('object',objets.tx(self.lang)['button'],'🎒'))
            for k,label,emoji in buttons:
                async def show(i,k=k):await self.switch(i,mode='results',kind=k,query='',page=0)
                self.btn(label,show,row=1,emoji=emoji)
            return e
        if self.mode=='results' and self.kind in ('weapon','object') and not self.wtype and not self.query.strip():
            cats=weapons.types() if self.kind=='weapon' else objets.categories()
            label=(lambda c:weapons.type_label(c,self.lang)) if self.kind=='weapon' else (lambda c:objets.cat_label(c,self.lang))
            word=(weapons if self.kind=='weapon' else objets).tx(self.lang)
            plural=word['weapons'] if self.kind=='weapon' else word['items']
            e=embed(('⚔️ ' if self.kind=='weapon' else '🎒 ')+word['button'],'\n'.join(f'• {label(c)} — {n}' for c,n in cats) or t[5],self.lang)
            if cats:
                s=discord.ui.Select(placeholder=word['by_type' if self.kind=='weapon' else 'by_cat'],row=0,options=[discord.SelectOption(label=label(c),value=c,description=f'{n} {plural}') for c,n in cats[:25]])
                async def pick(i):await self.switch(i,mode='results',kind=self.kind,wtype=s.values[0],query='',page=0)
                s.callback=pick;self.add_item(s)
            return e
        if self.mode=='results':
            rows=search_all(self.query,self.kind,5000 if self.kind in ('weapon','object') else 1000,self.wtype);chunk,pages=self.paginate(rows)
            e=embed('🔎 '+((objets.cat_label(self.wtype,self.lang) if self.kind=='object' else weapons.type_label(self.wtype,self.lang)) if self.wtype else t[27]),t[5] if not rows else f'{len(rows)} • {pages}\n'+'\n'.join('• '+esc(display_name(r,self.lang))+' — '+list_detail(r,self.lang,bool(self.wtype)) for r in chunk),self.lang)
            return e
        cid=self.model_creature()
        if cid and self.layout!='full':return self.model_page(cid)
        r=DB.entity(self.key)
        if not r:
            w=weapons.weapon(self.key)
            o=None if w else objets.get(self.key)
            c=None if (w or o) else monstres.creature(self.key)
            a=None if (w or o or c) else monstres.area(self.key)
            if a:return self.area_page(a)
            if not w and not o and not c:return embed(t[0],t[5],self.lang)
            title,desc,fields,chain,footer=weapons.card(w,self.lang) if w else objets.card(o,self.lang) if o else monstres.card(c,self.lang)
            e=embed(title,desc,self.lang);e.set_footer(text='⚜️ REBIRTH • '+footer)
            for n,v,inline in fields:e.add_field(name=n,value=v,inline=inline)
            self.select_entries(chain);self.back_to_card()
            return e
        if r['kind']=='zone':
            return self.area_page(r)
        if r['kind']=='monster':
            g=DB.groups(r['id']);hp=DB.hp(r['id'],self.level);items=DB.monster_items(r['id']);unique={x['id']:x for x in items}
            chunk,pages=self.paginate(list(unique.values()))
            e=embed('🐉 '+display_name(r,self.lang),f"🗺️ {d['zone']}\n{d['version']}",self.lang)
            if self.level is not None:
                label=f"❤️ {d['hp']} — {t[12]} {self.level}"
            else:
                label='❤️ '+d['covered']
            e.add_field(name=label,value=(hp_text(hp,self.level,self.lang)+'\n'+d['caveat'])[:1024],inline=False)
            lines=[]
            for x in chunk:
                tables={z['table_id'] for z in items if z['id']==x['id']}
                context=drop_contexts(g,tables,self.lang)
                lines.append('• '+esc(display_name(x,self.lang))+(' — '+context if context else ''))
            e.add_field(name=f"💎 {d['drops']} ({len(unique)}) • {pages}",value=('\n'.join(lines) or t[5])[:1024],inline=False)
            e.add_field(name='ℹ️',value=d['unknown'],inline=False)
            for n,v,inline in monstres.zone_fields(r['id'],self.lang):e.add_field(name=n,value=v,inline=inline)
            if self.base is not None:
                from geonet.encyclopedia.rebirth_monster_photos_data import approved
                from geonet.encyclopedia.rebirth_monster_photos import text
                self.photo=approved(self.base.db,self.base.GID,r['id'])
                if self.photo:
                    e.set_image(url='attachment://monstre.'+self.photo[1])
                    e.add_field(name='📸 '+text(self.lang,'photo'),value=text(self.lang,'locked')+' • '+text(self.lang,self.photo[2]),inline=False)
                async def propose(i):await i.response.send_message(text(self.lang,'instructions'),ephemeral=True)
                self.btn(text(self.lang,'alternative' if self.photo else 'propose'),propose,row=1,emoji='📸')
            self.back_to_card()
            return e
        sources=DB.item_sources(r['id']);self.select_entries(list({x['id']:x for x in sources}.values()))
        e=embed('💎 '+display_name(r,self.lang),f"🗺️ {d['zone']}\n{d['version']}",self.lang)
        lines=[]
        for monster in {x['id']:x for x in sources}.values():
            tables={x['table_id'] for x in sources if x['id']==monster['id']}
            context=drop_contexts(DB.groups(monster['id']),tables,self.lang)
            lines.append('• '+esc(display_name(monster,self.lang))+' — '+context)
        e.add_field(name='🐉 '+d['sources'],value=('\n'.join(lines) or t[5])[:1024],inline=False)
        e.add_field(name='ℹ️',value=d['unknown'],inline=False)
        o=objets.get(r['id'])
        if o:
            for n,v,inline in objets.fields_for(o,self.lang):e.add_field(name=n,value=v,inline=inline)
        return e


async def send_encyclopedia(base,i,query='',kind=None,level=None):
    lang=language_for(base,i)
    try:
        rows=resolve_all(query,kind) if query.strip() else []
        if len(rows)==1: v=EncyclopediaView(base,i.user.id,lang,mode='detail',key=rows[0]['id'],level=level)
        else: v=EncyclopediaView(base,i.user.id,lang,mode='results' if query or kind else 'home',query=query,kind=kind,level=level)
    except (sqlite3.Error,OSError):
        LOG.exception('Encyclopedia unavailable');return await i.response.send_message(tx(lang)[26],ephemeral=True)
    await i.response.send_message(embed=v.content,view=v,files=v.files(),ephemeral=True,allowed_mentions=discord.AllowedMentions.none())


def install(base):
    # No command replacement: a conflict is logged and leaves the existing command intact.
    def ac(kind=None):
        async def complete(i:discord.Interaction,current:str):
            if i.guild_id!=base.GID or not (i.user.guild_permissions.manage_guild or base.has_any(i.user,[base.MEMBER]+base.MOD+base.PROJECT+[base.ORDER[7]])):return []
            try:
                lang=language_for(base,i)
                return [app_commands.Choice(name=(display_name(r,lang)+' • '+category(r,lang))[:100],value=r['id']) for r in search_all(current,kind,25)]
            except (sqlite3.Error,OSError):return []
        return complete
    @app_commands.command(name='encyclopedie',description='Encyclopédie royale : rechercher par nom / Search / 検索')
    @app_commands.autocomplete(nom=ac())
    async def encyclopedia(i:discord.Interaction,nom:str=''):
        await send_encyclopedia(base,i,nom)
    @app_commands.command(name='monstre',description='Consulter un monstre et ses PV de base / Monster / モンスター')
    @app_commands.autocomplete(nom=ac('monster'))
    async def monster(i:discord.Interaction,nom:str,niveau:app_commands.Range[int,1,110]=None):
        await send_encyclopedia(base,i,nom,'monster',niveau)
    @app_commands.command(name='objet',description='Rechercher un objet et ses sources / Item / アイテム')
    @app_commands.autocomplete(nom=ac('item'))
    async def item(i:discord.Interaction,nom:str):await send_encyclopedia(base,i,nom,'item')
    @app_commands.command(name='materiau',description='Rechercher les références de butin / Drop references / ドロップ')
    @app_commands.autocomplete(nom=ac('item'))
    async def material(i:discord.Interaction,nom:str):await send_encyclopedia(base,i,nom,'item')
    for cmd in (encyclopedia,monster,item,material):
        if base.tree.get_command(cmd.name):LOG.warning('Encyclopedia command conflict: %s',cmd.name)
        else:base.tree.add_command(cmd)
