"""Owner-controlled publishing. No startup posts, role/channel edits or member-history export."""
import asyncio
import logging
import re
import discord
from discord import app_commands
from geonet.editorial import rebirth_editorial_data as d
from geonet.localization.rebirth_langues import make_view, language_for, BUTTONS

log=logging.getLogger(__name__)
L={'FR':{'title':'Guide des salons Rebirth','select':'Choisir une catégorie','commands':'Commandes','none':'Aucun salon accessible dans cette catégorie.'},'US':{'title':'Rebirth channel guide','select':'Choose a category','commands':'Commands','none':'No accessible channels in this category.'},'JP':{'title':'Rebirth チャンネルガイド','select':'カテゴリーを選択','commands':'コマンド','none':'このカテゴリーに閲覧可能なチャンネルはありません。'}}


def owner(base,i):
    return (base.GID==d.GUILD_ID and i.guild is not None and i.guild.id==d.GUILD_ID and i.user.id==i.guild.owner_id)


def resolve(base,guild,room):
    if guild is None or guild.id!=d.GUILD_ID or base.GID!=d.GUILD_ID: return None
    cid=room['id']
    if cid is None:
        # Only the support panel registered by the existing donation module.
        from geonet.support.rebirth_dons_data import config
        cid=config(base.db,guild.id)[1]
    ch=guild.get_channel(cid) if cid else None
    kind={'text':discord.TextChannel,'forum':discord.ForumChannel,'voice':discord.VoiceChannel}[room['kind']]
    if not isinstance(ch,kind) or ch.category_id!=room['category'] or ch.name!=room['name']: return None
    return ch


def player_commands(room):
    from geonet.core.rebirth_notifications import CATALOG
    return list(dict.fromkeys(c for c in re.findall(r'/([a-z_]+)',room['commands']) if c in CATALOG))


def embed_for(room,lang):
    title=room['name'].replace('・',' ',1)
    prefix={'FR':'Guide du salon','US':'Channel guide','JP':'チャンネルガイド'}[lang]
    e=discord.Embed(title=f'⚜️ {prefix} — {title}',description=room['texts'][lang],colour=0xD4AF37)
    cmds=player_commands(room)
    if cmds: e.add_field(name=L[lang]['commands'],value=' • '.join('`/'+c+'`' for c in cmds),inline=False)
    e.set_footer(text=d.marker(room['key']))
    return e


def owned(message,bot_id,key):
    if message.author.id!=bot_id or message.content or message.attachments or len(message.embeds)!=1: return False
    if getattr(message.embeds[0].footer,'text',None)!=d.marker(key): return False
    ids=[getattr(c,'custom_id',None) for row in message.components for c in row.children]
    allowed={f'wkc:lang:editorial:{code}' for code,_,_ in BUTTONS}
    return not ids or (len(ids)==len(allowed) and set(ids)==allowed)


def public_language(room):
    return 'US' if room['key']=='village-square-en' else 'FR'


def ensure_write(guild,ch,room):
    p=ch.permissions_for(guild.me)
    if not all(getattr(p,k,False) for k in ('view_channel','read_message_history','send_messages','embed_links')):
        raise ValueError('Permissions du bot insuffisantes ; aucune modification.')
    if room['category']==1580334555951403118:
        # Only known staff roles (or roles with moderation rights) may see these indexes.
        staff={1580379457800249435,1580379459242954833,1580334408970281070}
        for role in guild.roles:
            if not role.managed and role.id not in staff and not role.permissions.administrator and ch.permissions_for(role).view_channel:
                raise ValueError('Salon du Conseil royal visible par un rôle non staff ; vérifier les permissions.')
        for member in guild.members:
            if member.bot or member.id==guild.owner_id or member.guild_permissions.administrator or any(r.id in staff for r in member.roles): continue
            if ch.permissions_for(member).view_channel: raise ValueError('Salon du Conseil royal visible par un membre non staff.')


async def find_marker(guild,ch,room,bot_id):
    key=room['key']; found=[]
    if room['kind']=='text':
        async for msg in ch.history(limit=None):
            if msg.author.id==bot_id and any(getattr(e.footer,'text',None)==d.marker(key) for e in msg.embeds):
                found.append((ch,msg))
    else:
        # Stable forum title: inspect both active and archived topics, including renamed managed topics via registry.
        name='[REBIRTH] Guide — '+room['key']
        threads={t.id:t for t in await guild.active_threads() if t.parent_id==ch.id and t.name==name}
        async for t in ch.archived_threads(limit=None):
            if t.name==name: threads[t.id]=t
        for t in threads.values():
            msg=await t.fetch_message(t.id)
            if not owned(msg,bot_id,key): raise ValueError('Sujet homonyme non géré ; vérifier manuellement.')
            found.append((t,msg))
    if len(found)>1: raise ValueError('Plusieurs publications éditoriales détectées ; vérifier manuellement.')
    return found[0] if found else None


async def existing(base,guild,ch,room):
    row=d.get(base.db,room['key'])
    if row and row[0]!=ch.id: raise ValueError('Salon enregistré différent ; aucune modification.')
    if row and row[3]=='published':
        target=ch if row[1] is None else await guild.fetch_channel(row[1])
        if row[1] is not None and (not isinstance(target,discord.Thread) or target.parent_id!=ch.id):
            raise ValueError('Sujet enregistré déplacé ; aucune modification.')
        msg=await target.fetch_message(row[2])
        return target,msg
    return await asyncio.wait_for(find_marker(guild,ch,room,base.client.user.id),timeout=90)


async def publish(base,guild,ch,room,actor,view):
    if not d.publishable(room) or resolve(base,guild,room)!=ch: raise ValueError('Salon protégé, absent ou modifié.')
    if actor!=guild.owner_id: raise ValueError('Seul le propriétaire peut publier.')
    ensure_write(guild,ch,room)
    row=d.get(base.db,room['key']); found=await existing(base,guild,ch,room)
    kwargs={'embed':embed_for(room,public_language(room)),'view':view,'allowed_mentions':discord.AllowedMentions.none()}
    if found:
        target,msg=found
        if not owned(msg,base.client.user.id,room['key']): raise ValueError('Message ou composants non reconnus ; aucune modification.')
        if room['kind']=='forum' and (target.archived or target.locked): raise ValueError('Sujet archivé/verrouillé : le rouvrir manuellement avant actualisation.')
        await msg.edit(**kwargs)
        d.save(base.db,room['key'],ch.id,target.id if room['kind']=='forum' else None,msg.id,actor,'actualiser')
        return msg,'actualisée'
    if row: raise ValueError('Publication enregistrée ou en attente mais introuvable. Vérification manuelle requise ; aucun doublon créé.')
    if room['kind']=='forum' and ch.flags.require_tag:
        tags=[t for t in ch.available_tags if not t.moderated and t.name.strip().casefold() in ('guide','tuto','tutoriel','information','infos')]
        if len(tags)!=1: raise ValueError('Ce forum exige une étiquette ; il faut une seule étiquette Guide/Tuto/Information non modérée.')
        kwargs['applied_tags']=tags
    if not d.reserve(base.db,room['key'],ch.id): raise ValueError('Publication déjà réservée.')
    # If Discord returns an ambiguous error, leave reservation; never retry a blind send.
    if room['kind']=='forum':
        result=await ch.create_thread(name='[REBIRTH] Guide — '+room['key'],**kwargs)
        target,msg=result.thread,result.message
    else:
        msg=await ch.send(**kwargs);target=ch
    d.save(base.db,room['key'],ch.id,target.id if room['kind']=='forum' else None,msg.id,actor,'publier')
    return msg,'publiée'


def install(base):
    d.migrate(base.db)
    lock=asyncio.Lock()
    def render(i,lang):
        for room in d.ROOMS.values():
            row=d.get(base.db,room['key'])
            if row and row[3]=='published' and i.message.id==row[2] and i.channel_id==(row[1] or row[0]) and owned(i.message,base.client.user.id,room['key']):
                return {'embed':embed_for(room,lang)}
        return None
    def lang_view(): return make_view(base,'editorial',render)
    base.client.add_view(lang_view())

    class Desk(discord.ui.View):
        def __init__(self,i,admin):
            super().__init__(timeout=300); self.uid=i.user.id; self.guild=i.guild; self.member=i.user; self.admin=admin
            self.lang='FR' if admin else language_for(base,i);self.category=None;self.room=None;self.busy=False;self.checked_room=None
            self.rebuild()
        async def interaction_check(self,i):
            if i.user.id==self.uid and i.guild_id==d.GUILD_ID and (not self.admin or owner(base,i)) and not self.busy: return True
            await i.response.send_message('Action indisponible / Not available / 利用できません。',ephemeral=True);return False
        def rooms(self,member):
            rows=[r for r in d.ROOMS.values() if r['category']==self.category]
            return rows if self.admin else [r for r in rows if (ch:=resolve(base,self.guild,r)) and ch.permissions_for(member).view_channel]
        def rebuild(self):
            self.clear_items()
            cats=d.CATEGORIES if self.admin else [c for c in d.CATEGORIES if any(r['category']==c['id'] and (ch:=resolve(base,self.guild,r)) and ch.permissions_for(self.member).view_channel for r in d.ROOMS.values())]
            if not cats: return
            cat=discord.ui.Select(placeholder='Choisir une catégorie' if self.admin else L[self.lang]['select'],options=[discord.SelectOption(label=c['name'][:100],value=str(c['id']),default=c['id']==self.category) for c in cats],row=0)
            async def select_cat(i):
                self.category=int(cat.values[0]);self.room=None;self.checked_room=None;self.rebuild();await i.response.edit_message(embed=self.summary(i.user),view=self)
            cat.callback=select_cat;self.add_item(cat)
            if not self.admin or self.category is None: return
            rows=self.rooms(None)
            sel=discord.ui.Select(placeholder='Choisir un salon',options=[discord.SelectOption(label=r['name'][:100],value=r['key'],description=r['priority']+' • '+r['kind'],default=r['key']==self.room) for r in rows],row=1)
            async def select_room(i):
                self.room=sel.values[0];self.checked_room=None;self.rebuild();await i.response.edit_message(embed=self.preview(),view=self)
            sel.callback=select_room;self.add_item(sel)
            if self.room is None:return
            room=d.ROOMS[self.room]
            for lang,label in [('FR','🇫🇷 FR'),('US','🇺🇸 EN'),('JP','🇯🇵 JP')]:
                b=discord.ui.Button(label=label,style=discord.ButtonStyle.secondary,row=2)
                async def show(i,lang=lang,room=room):
                    await i.response.send_message(embed=embed_for(room,lang),ephemeral=True,allowed_mentions=discord.AllowedMentions.none())
                b.callback=show;self.add_item(b)
            check=discord.ui.Button(label='Vérifier l’existant',style=discord.ButtonStyle.secondary,row=3,disabled=resolve(base,self.guild,room) is None or room['kind']=='voice')
            async def inspect_room(i,room=room):
                if self.busy or self.room!=room['key'] or not owner(base,i):return await i.response.send_message('Aperçu expiré.',ephemeral=True)
                self.busy=True
                self.checked_room=None
                try:
                    await i.response.defer()
                    ch=resolve(base,i.guild,room)
                    if not ch or not ch.permissions_for(i.guild.me).read_message_history: raise ValueError('Salon ou historique inaccessible.')
                    if room['kind']=='text':
                        # Read only a bounded sample. No conversation text is retained or exported.
                        recent=[m async for m in ch.history(limit=50)]
                        posts=[m for m in recent if m.author.id==base.client.user.id]
                        desc=f'{len(posts)} message(s) du bot sur les {len(recent)} derniers messages. Un ancien guide peut exister hors de cet échantillon.'
                        if posts: desc+='\n'+'\n'.join(f'[Message du bot {n+1}]({m.jump_url})' for n,m in enumerate(posts[:5]))
                    else:
                        active=[t for t in await i.guild.active_threads() if t.parent_id==ch.id]
                        archived=[t async for t in ch.archived_threads(limit=30)]
                        desc=f'{len(active)} sujet(s) actif(s), {len(archived)} sujet(s) archivé(s) consultés (30 maximum). Vérifie les guides déjà publiés dans le forum.'
                        if active: desc+='\n'+'\n'.join(f'[Sujet actif {n+1}]({t.jump_url})' for n,t in enumerate(active[:5]))
                    if d.publishable(room):
                        row=d.get(base.db,room['key'])
                        if row and row[3]=='published':
                            target,msg=await existing(base,i.guild,ch,room)
                            desc+='\nRéférence éditoriale : '+ ('[reconnue]('+msg.jump_url+')' if owned(msg,base.client.user.id,room['key']) else 'non reconnue ; aucune actualisation autorisée.')
                    self.checked_room=room['key']
                    self.rebuild()
                    e=self.preview()
                    e.add_field(name='Échantillon de l’existant',value=desc[:1024],inline=False)
                    await i.edit_original_response(embed=e,view=self,allowed_mentions=discord.AllowedMentions.none())
                except Exception:
                    log.exception('Vérification éditoriale interrompue')
                    self.checked_room=None
                    self.rebuild()
                    await i.edit_original_response(embed=self.preview(),view=self)
                    await i.followup.send('Vérification impossible ; consulte le salon manuellement.',ephemeral=True)
                finally:self.busy=False
            check.callback=inspect_room;self.add_item(check)
            b=discord.ui.Button(label='Confirmer publication / MAJ',style=discord.ButtonStyle.success,row=3,disabled=not d.publishable(room) or resolve(base,self.guild,room) is None or self.checked_room!=room['key'])
            async def apply(i,room=room):
                if self.busy or self.room!=room['key'] or self.checked_room!=room['key'] or not owner(base,i):return await i.response.send_message('Aperçu expiré.',ephemeral=True)
                self.busy=True
                try:
                    await i.response.defer(ephemeral=True,thinking=True)
                    async with lock:
                        ch=resolve(base,i.guild,room)
                        if ch is None: raise ValueError('Salon non reconnu.')
                        msg,state=await publish(base,i.guild,ch,room,i.user.id,lang_view())
                    d.review(base.db,room['key'],i.user.id,'publie')
                    await i.followup.send(f'✅ Publication {state} : {msg.jump_url}',ephemeral=True,allowed_mentions=discord.AllowedMentions.none())
                except ValueError as exc:
                    await i.followup.send(str(exc),ephemeral=True)
                except Exception:
                    log.exception('Publication éditoriale interrompue')
                    await i.followup.send('Publication interrompue. Vérifie le salon avant toute nouvelle action ; aucun renvoi aveugle.',ephemeral=True)
                finally:self.busy=False
            b.callback=apply;self.add_item(b)
            keep=discord.ui.Button(label='Conserver / marquer vérifié',style=discord.ButtonStyle.secondary,row=4,disabled=resolve(base,self.guild,room) is None or (room['kind']!='voice' and self.checked_room!=room['key']))
            async def keep_room(i,room=room):
                if not owner(base,i) or self.room!=room['key'] or not resolve(base,i.guild,room) or (room['kind']!='voice' and self.checked_room!=room['key']):
                    return await i.response.send_message('Aperçu expiré.',ephemeral=True)
                d.review(base.db,room['key'],i.user.id,'conserver')
                await i.response.send_message('✅ Salon marqué vérifié. Aucun message modifié.',ephemeral=True)
            keep.callback=keep_room;self.add_item(keep)
        def summary(self,member):
            e=discord.Embed(title='👑 Archiviste royal — audit éditorial' if self.admin else L[self.lang]['title'],colour=0xD4AF37)
            if self.category is None:
                e.description=(f'Choisis une catégorie. {sum(bool(d.reviewed(base.db,k)) for k in d.ROOMS)}/46 décisions enregistrées. Aucun message automatique. Les panneaux fonctionnels sont protégés.' if self.admin else L[self.lang]['select']);return e
            lines=[]
            for room in self.rooms(member):
                ch=resolve(base,self.guild,room)
                if self.admin:
                    row=d.get(base.db,room['key']);state='absent/modifié' if ch is None else ('vocal' if room['kind']=='voice' else 'panneau à conserver' if room['protected'] else 'référence enregistrée' if row and row[3]=='published' else 'à vérifier' if not row else 'en attente')
                    decision=d.reviewed(base.db,room['key'])
                    lines.append(f"**{room['name']}** — {state}" + (f' • ✅ {decision}' if decision else ''))
                else:
                    cmds=player_commands(room)
                    suffix='\n'+L[self.lang]['commands']+': '+ ' • '.join('`/'+c+'`' for c in cmds) if cmds else ''
                    lines.append(f'{ch.mention} — {room["texts"][self.lang]}'+suffix)
            e.description='\n\n'.join(lines) or L[self.lang]['none']
            if len(e.description)>4096:e.description=e.description[:4080]+'…'
            return e
        def preview(self):
            room=d.ROOMS[self.room];e=embed_for(room,public_language(room));e.title='APERÇU PRIVÉ — '+room['name'];e.add_field(name='Plan éditorial',value=room['plan'],inline=False);e.add_field(name='Commandes',value=room['commands'],inline=False)
            ch=resolve(base,self.guild,room);row=d.get(base.db,room['key'])
            status='Salon absent ou déplacé' if not ch else f'Destination : {ch.mention}'
            if room['protected']:status+='\n'+room['protected']
            elif room['kind']=='voice':status+='\nAucune publication.'
            else:status+='\n'+('Actualisation de notre référence enregistrée.' if row and row[3]=='published' else 'Clique sur Vérifier l’existant, puis examine le salon avant de confirmer. Le bot ne remplace aucun autre message.')
            e.add_field(name='Contrôle avant publication',value=status,inline=False);return e
    @base.tree.command(name='editorial',description='Propriétaire : auditer et publier les guides de chaque salon')
    @app_commands.default_permissions(administrator=True)
    async def editorial(i:discord.Interaction):
        if not owner(base,i):return await i.response.send_message('Réservé au propriétaire du serveur Rebirth.',ephemeral=True)
        v=Desk(i,True);await i.response.send_message(embed=v.summary(i.user),view=v,ephemeral=True,allowed_mentions=discord.AllowedMentions.none())
    @base.tree.command(name='salons',description='Guide des salons Rebirth / Channel guide / チャンネルガイド')
    async def salons(i:discord.Interaction):
        if i.guild_id!=d.GUILD_ID or base.GID!=d.GUILD_ID:return await i.response.send_message('Rebirth uniquement.',ephemeral=True)
        v=Desk(i,False);await i.response.send_message(embed=v.summary(i.user),view=v,ephemeral=True,allowed_mentions=discord.AllowedMentions.none())
