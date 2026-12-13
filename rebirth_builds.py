"""Interactive build library. All responses are private; publishing is opt-in.
No Discord server configuration changes are performed by this module.
"""
import discord
from discord import app_commands
import rebirth_builds_data as data

GOLD=0xD4AF37
BLUE=0x203C61
MODES={'public':'📚 Bibliothèque publique','mine':'🗡️ Mes builds','favorites':'⭐ Mes favoris'}
NONE=discord.AllowedMentions.none()


def text(value, limit=1000):
    return discord.utils.escape_mentions(discord.utils.escape_markdown(str(value)))[:limit] or '—'


def embed(title, description=''):
    e=discord.Embed(title=title, description=description or None, colour=GOLD)
    e.set_footer(text='⚜️ REBIRTH • Archives royales — builds communautaires, non officiels')
    return e


async def allowed(base,i,uid=None):
    if i.guild_id != base.GID or (uid is not None and i.user.id!=uid):
        if not i.response.is_done(): await i.response.send_message('Interface non accessible.',ephemeral=True)
        return False
    return await base.tree.interaction_check(i)


def build_embed(base,i,b):
    e=embed('⚔️ '+text(b['title'],180),f"Build #{b['id']} • {'🌍 Publié dans la bibliothèque' if b['public'] else '🔒 Brouillon privé'}")
    e.add_field(name='🗡️ Arme',value=text(b['weapon']),inline=True)
    e.add_field(name='🛡️ Spécialité',value=text(b['speciality']),inline=True)
    e.add_field(name='🎮 Version',value=text(b['version']),inline=True)
    if b['owner']==i.user.id: author='Toi'
    else:
        member=i.guild.get_member(b['owner']); author=text(member.display_name,100) if member else 'Ancien aventurier'
    e.add_field(name='✍️ Auteur',value=author,inline=True)
    for key,label in [('equipment','🛡️ Équipement'),('skills','📜 Compétences et combos'),('stats','📊 Statistiques'),('strategy','🎯 Stratégie')]:
        e.add_field(name=label,value=text(b[key]),inline=False)
    return e


async def detail(base,i,bid,edit=False):
    b=data.get(base.db,i.guild_id,i.user.id,bid)
    if not b: return await i.response.send_message('Build introuvable ou privé.',ephemeral=True)
    kw={'embed':build_embed(base,i,b),'view':Detail(base,i.user.id,b),'allowed_mentions':NONE}
    if edit: await i.response.edit_message(**kw)
    else: await i.response.send_message(**kw,ephemeral=True)


class Meta(discord.ui.Modal):
    def __init__(self,base,uid,b=None):
        super().__init__(title='📜 Créer un build' if b is None else '📜 Modifier le build',timeout=300)
        self.base,self.uid,self.bid=base,uid,b['id'] if b else None
        self.inputs={}
        for k,label in [('title','Nom du build'),('weapon','Arme principale'),('speciality','Spécialité / rôle'),('version','Version du jeu (ex. JAP 1.15)')]:
            t=discord.ui.TextInput(label=label,max_length=data.FIELDS[k],required=k in ('title','weapon'),default=(b or {}).get(k) or None)
            self.inputs[k]=t; self.add_item(t)
    async def on_submit(self,i):
        if not await allowed(self.base,i,self.uid): return
        values={k:t.value for k,t in self.inputs.items()}
        try:
            if self.bid is None: self.bid=data.create(self.base.db,i.guild_id,self.uid,values)
            elif not data.update(self.base.db,i.guild_id,self.uid,self.bid,values): raise ValueError('Build inaccessible.')
        except ValueError as exc: return await i.response.send_message(str(exc),ephemeral=True)
        await detail(self.base,i,self.bid)


class Content(discord.ui.Modal):
    def __init__(self,base,uid,b):
        super().__init__(title='🛡️ Équipements et stratégie',timeout=300)
        self.base,self.uid,self.bid=base,uid,b['id']; self.inputs={}
        for k,label in [('equipment','Armes, armures et accessoires'),('skills','Compétences et combos'),('stats','Statistiques du personnage'),('strategy','Stratégie, conseils et variantes')]:
            t=discord.ui.TextInput(label=label,max_length=data.FIELDS[k],required=False,style=discord.TextStyle.paragraph,default=b[k] or None)
            self.inputs[k]=t; self.add_item(t)
    async def on_submit(self,i):
        if not await allowed(self.base,i,self.uid): return
        if not data.update(self.base.db,i.guild_id,self.uid,self.bid,{k:t.value for k,t in self.inputs.items()}):
            return await i.response.send_message('Build inaccessible.',ephemeral=True)
        await detail(self.base,i,self.bid)


class Confirm(discord.ui.View):
    def __init__(self,base,uid,bid,action):
        super().__init__(timeout=90); self.base,self.uid,self.bid,self.action=base,uid,bid,action
    async def interaction_check(self,i): return await allowed(self.base,i,self.uid)
    @discord.ui.button(label='Confirmer',style=discord.ButtonStyle.danger)
    async def confirm(self,i,button):
        if self.action=='delete':
            ok=data.delete(self.base.db,i.guild_id,self.uid,self.bid)
            await i.response.edit_message(content='Build supprimé.' if ok else 'Build inaccessible.',embed=None,view=None)
        else:
            if not data.visibility(self.base.db,i.guild_id,self.uid,self.bid,True):
                return await i.response.edit_message(content='Build inaccessible.',view=None)
            await detail(self.base,i,self.bid,edit=True)
        self.stop()
    @discord.ui.button(label='Annuler',style=discord.ButtonStyle.secondary)
    async def cancel(self,i,button):
        await i.response.edit_message(content='Action annulée.',view=None); self.stop()


class Detail(discord.ui.View):
    def __init__(self,base,uid,b):
        super().__init__(timeout=300); self.base,self.uid,self.bid=base,uid,b['id']
        if b['owner']!=uid:
            for item in (self.meta,self.content,self.publish,self.delete): self.remove_item(item)
        else: self.publish.label='Rendre privé' if b['public'] else 'Publier dans la bibliothèque'
        self.share.disabled=not bool(b['public'])
        self.fav.label='Retirer des favoris' if data.favorite(base.db,base.GID,uid,self.bid) else 'Ajouter aux favoris'
    async def interaction_check(self,i): return await allowed(self.base,i,self.uid)
    def own(self,i):
        b=data.get(self.base.db,i.guild_id,self.uid,self.bid)
        return b if b and b['owner']==self.uid else None
    @discord.ui.button(label='Modifier le nom',emoji='✏️',row=0)
    async def meta(self,i,button):
        b=self.own(i)
        if b: await i.response.send_modal(Meta(self.base,self.uid,b))
        else: await i.response.send_message('Build inaccessible.',ephemeral=True)
    @discord.ui.button(label='Équipement et stratégie',emoji='🛡️',row=0)
    async def content(self,i,button):
        b=self.own(i)
        if b: await i.response.send_modal(Content(self.base,self.uid,b))
        else: await i.response.send_message('Build inaccessible.',ephemeral=True)
    @discord.ui.button(label='Publier',emoji='📚',style=discord.ButtonStyle.primary,row=1)
    async def publish(self,i,button):
        b=self.own(i)
        if not b: return await i.response.send_message('Build inaccessible.',ephemeral=True)
        if b['public']:
            data.visibility(self.base.db,i.guild_id,self.uid,self.bid,False)
            return await detail(self.base,i,self.bid,edit=True)
        await i.response.send_message('Publier ce build pour tous les membres autorisés du serveur ? Tu pourras le rendre privé à tout moment. Les informations sont déclaratives.',view=Confirm(self.base,self.uid,self.bid,'publish'),ephemeral=True)
    @discord.ui.button(label='Favoris',emoji='⭐',row=1)
    async def fav(self,i,button):
        try: data.toggle_favorite(self.base.db,i.guild_id,self.uid,self.bid)
        except ValueError: return await i.response.send_message('Build inaccessible.',ephemeral=True)
        await detail(self.base,i,self.bid,edit=True)
    @discord.ui.button(label='Supprimer',emoji='🗑️',style=discord.ButtonStyle.danger,row=1)
    async def delete(self,i,button):
        if not self.own(i): return await i.response.send_message('Build inaccessible.',ephemeral=True)
        await i.response.send_message('Supprimer définitivement ce build et ses favoris associés ?',view=Confirm(self.base,self.uid,self.bid,'delete'),ephemeral=True)
    @discord.ui.button(label='Partager la référence',emoji='📤',row=2)
    async def share(self,i,button):
        b=data.get(self.base.db,i.guild_id,self.uid,self.bid)
        if not b or not b['public']:
            return await i.response.send_message('Publie le build avant de partager sa référence.',ephemeral=True)
        await i.response.send_message(f"Copie cette référence dans un salon approprié : **{text(b['title'],160)}** — build #{self.bid}. Pour le consulter, utilise `/build numero:{self.bid}`.",allowed_mentions=NONE,ephemeral=True)
    @discord.ui.button(label='Bibliothèque',emoji='↩️',row=2)
    async def back(self,i,button): await send_library(self.base,i,edit=True)


class Search(discord.ui.Modal,title='🔎 Rechercher un build'):
    query=discord.ui.TextInput(label='Nom, arme, spécialité ou version',required=False,max_length=80)
    def __init__(self,base,uid,mode):
        super().__init__(timeout=300); self.base,self.uid,self.mode=base,uid,mode
    async def on_submit(self,i):
        if await allowed(self.base,i,self.uid): await send_library(self.base,i,self.mode,self.query.value)


class Library(discord.ui.View):
    def __init__(self,base,uid,mode,query,page,last,rows):
        super().__init__(timeout=300); self.base,self.uid,self.mode,self.query,self.page=base,uid,mode,query,page
        self.prev.disabled=page==0; self.next.disabled=page==last
        if rows:
            pick=discord.ui.Select(placeholder='Choisir un build',row=0,options=[discord.SelectOption(label=f'#{r[0]} · {r[1]}'[:100],description=r[2][:100],value=str(r[0])) for r in rows])
            async def selected(i):
                if await allowed(base,i,uid): await detail(base,i,int(pick.values[0]),edit=True)
            pick.callback=selected; self.add_item(pick)
        for item,mode_id in [(self.public,'public'),(self.mine,'mine'),(self.favorites,'favorites')]: item.disabled=mode==mode_id
    async def interaction_check(self,i): return await allowed(self.base,i,self.uid)
    @discord.ui.button(label='Publics',emoji='📚',row=1)
    async def public(self,i,button): await send_library(self.base,i,'public',edit=True)
    @discord.ui.button(label='Mes builds',emoji='🗡️',row=1)
    async def mine(self,i,button): await send_library(self.base,i,'mine',edit=True)
    @discord.ui.button(label='Favoris',emoji='⭐',row=1)
    async def favorites(self,i,button): await send_library(self.base,i,'favorites',edit=True)
    @discord.ui.button(label='Créer',emoji='➕',style=discord.ButtonStyle.success,row=1)
    async def create(self,i,button): await i.response.send_modal(Meta(self.base,self.uid))
    @discord.ui.button(label='Recherche',emoji='🔎',row=2)
    async def search(self,i,button): await i.response.send_modal(Search(self.base,self.uid,self.mode))
    @discord.ui.button(label='Précédent',row=2)
    async def prev(self,i,button): await send_library(self.base,i,self.mode,self.query,self.page-1,True)
    @discord.ui.button(label='Suivant',row=2)
    async def next(self,i,button): await send_library(self.base,i,self.mode,self.query,self.page+1,True)
    @discord.ui.button(label='Effacer le filtre',row=2)
    async def reset(self,i,button): await send_library(self.base,i,self.mode,edit=True)


async def send_library(base,i,mode='public',query='',page=0,edit=False):
    rows,page,last,total=data.listing(base.db,i.guild_id,i.user.id,mode,query,page)
    e=embed(MODES[mode],f'{total} build(s) • Page {page+1}/{last+1}'+(f'\nFiltre : {text(query,100)}' if query else ''))
    for r in rows:
        e.add_field(name=f'#{r[0]} · {text(r[1],160)}',value=f'{text(r[2],100)} • {text(r[3],100)} • {text(r[4],100)}'+(' • 🔒 Privé' if not r[5] else ''),inline=False)
    if not rows: e.add_field(name='Aucun résultat',value='Crée ton premier build ou change le filtre.',inline=False)
    kw={'embed':e,'view':Library(base,i.user.id,mode,query,page,last,rows),'allowed_mentions':NONE}
    if edit: await i.response.edit_message(**kw)
    else: await i.response.send_message(**kw,ephemeral=True)


def install(base):
    data.migrate(base.db)
    @base.tree.command(name='build',description='Créer, rechercher ou consulter les builds communautaires')
    @app_commands.describe(numero='Numéro du build à consulter',recherche='Nom, arme, spécialité ou version')
    async def build(i:discord.Interaction,numero:int=None,recherche:str=None):
        if not await allowed(base,i): return
        if numero is not None: return await detail(base,i,numero)
        await send_library(base,i,query=(recherche or '')[:80])
    @base.tree.command(name='favoris',description='Retrouver tes builds favoris')
    async def favoris(i:discord.Interaction):
        if await allowed(base,i): await send_library(base,i,'favorites')
