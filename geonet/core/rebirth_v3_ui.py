"""Native Discord interfaces. No role, permission or channel configuration mutations."""
import io
import asyncio
import logging
import time
import json
from datetime import datetime, timezone
import discord
import geonet.localization.rebirth_i18n as i18n
from discord import app_commands
from geonet.core.rebirth_v3_storage import save_profile, session, change_session, parse_departure, session_meta, expire_sessions, toggle_reminder, due_reminders, claim_reminder, finish_reminder
from geonet.community.rebirth_players import install as install_players, profile_kwargs, private, extra
from geonet.community.rebirth_community import resolve_channel, links
from geonet.community.rebirth_builds import install as install_builds, send_library
from geonet.community.rebirth_distinctions import install as install_distinctions, send_awards

GOLD=0xD4AF37
BLUE=0x203C61

def card(title, description='', colour=GOLD):
    e=discord.Embed(title=title,description=description or None,colour=colour)
    e.set_footer(text='⚜️ REBIRTH • Le Gardien de GeoNet')
    return e

def safe(s): return discord.utils.escape_markdown(str(s))

def install(base):
    db, client, tree = base.db, base.client, base.tree
    install_builds(base)
    install_distinctions(base)
    # Replace only known obsolete implementations; leave other commands untouched.
    for name in ('profil', 'joueurs', 'groupe', 'roadmap', 'aide', 'sessions', 'rejoindre', 'quitter', 'fermer',
                 'roadmap_maj', 'profil_v3', 'annuaire_v3', 'expedition_v3', 'disponible_v3', 'roadmap_v3', 'export_v3'):
        tree.remove_command(name)
    async def allowed(i):
        return await tree.interaction_check(i)
    def region(member):
        names={r.name for r in getattr(member,'roles',[])}
        return ' / '.join(x for x in ('🇫🇷 FR','🇺🇸 US','🇯🇵 JP') if x in names) or 'Non renseignée'
    def profile(uid):
        return db.execute('''SELECT p.pseudo,p.platform,p.gr,d.level,d.speciality,d.availability,d.mentor
          FROM profiles p LEFT JOIN v3_profile_details d ON d.uid=p.uid WHERE p.uid=?''',(uid,)).fetchone()
    def profile_card(member):
        p=profile(member.id)
        if not p: return card('📜 Registre royal','Aucun profil publié. Utilise /profil pour créer le tien.')
        e=card('⚜️ '+safe(p[0]),'Registre royal des aventuriers',BLUE)
        e.set_thumbnail(url=member.display_avatar.url)
        for name,value in [('🏆 Rang GR',p[2]),('⭐ Niveau',p[3] if p[3] is not None else '—'),('🎮 Plateforme',p[1]),('🌍 Région',region(member)),('🗡️ Arme / spécialité',p[4] or '—'),('🕒 Disponibilité',p[5] or '—'),('🤝 Entraide',p[6] or '—')]:
            e.add_field(name=name,value=safe(value),inline=True)
        return e
    class ProfileModal(discord.ui.Modal,title='📜 Créer ou modifier ton profil'):
        def __init__(self,uid):
            super().__init__(timeout=300)
            self.uid=uid; p=profile(uid)
            self.pseudo=discord.ui.TextInput(label='Pseudo en jeu',max_length=60,default=str(p[0]) if p else None)
            self.platform=discord.ui.TextInput(label='Plateforme (PS3 ou RPCS3)',max_length=5,default=str(p[1]) if p else None)
            self.gr=discord.ui.TextInput(label='Rang GR (0–100)',max_length=3,default=str(p[2]) if p else None)
            self.level=discord.ui.TextInput(label='Niveau (1–100, facultatif)',required=False,max_length=3,default=str(p[3]) if p and p[3] is not None else None)
            self.speciality=discord.ui.TextInput(label='Arme principale / spécialité',required=False,max_length=120,default=p[4] if p and p[4] else None)
            for x in (self.pseudo,self.platform,self.gr,self.level,self.speciality): self.add_item(x)
        async def on_submit(self,i):
            if i.user.id!=self.uid or not await allowed(i): return
            try:
                platform=self.platform.value.strip().upper(); gr=int(self.gr.value); level=int(self.level.value) if self.level.value.strip() else None
                if platform not in ('PS3','RPCS3') or not 0<=gr<=100 or (level is not None and not 1<=level<=100) or not self.pseudo.value.strip(): raise ValueError
            except ValueError:
                return await i18n.send(i,'Vérifie le pseudo, la plateforme, le GR et le niveau.',ephemeral=True)
            save_profile(db,i.user.id,self.pseudo.value.strip(),platform,gr,level,self.speciality.value.strip())
            await i18n.send(i,'Profil enregistré. Tu peux gérer sa visibilité dans /moi.',**profile_kwargs(db,i.user,profile_card(i.user),i.user.id),ephemeral=True)
    class ProfileView(discord.ui.View):
        def __init__(self): super().__init__(timeout=None)
        @discord.ui.button(label='Modifier mon profil',emoji='✏️',custom_id='wkc:v3:profile:edit',style=discord.ButtonStyle.primary)
        async def edit(self,i,button):
            if await allowed(i): await i18n.modal(i,ProfileModal(i.user.id))
        @discord.ui.button(label='Voir mon profil',emoji='👤',custom_id='wkc:v3:profile:show')
        async def show(self,i,button):
            if await allowed(i): await i18n.send(i,**profile_kwargs(db,i.user,profile_card(i.user),i.user.id),ephemeral=True)
    Details, Preferences, Personal, dashboard = install_players(base,card,profile,profile_card,ProfileView)
    def directory_card(g,platform='Toutes',reg='Toutes',minimum=0):
        e=card('🔎 Registre des aventuriers',f'Plateforme : **{platform}** • Région : **{reg}** • GR ≥ {minimum}',BLUE)
        lines=[]
        for uid,p,plat,gr in db.execute('SELECT p.uid,p.pseudo,p.platform,p.gr FROM profiles p LEFT JOIN rebirth_player_extra x ON x.uid=p.uid WHERE p.gr>=? AND COALESCE(x.private,0)=0 ORDER BY p.gr DESC,p.pseudo',(minimum,)):
            m=g.get_member(uid)
            if m is None or (platform!='Toutes' and plat!=platform) or (reg!='Toutes' and reg not in region(m).split(' / ')): continue
            lines.append(f'**{safe(p)}** — {plat} · GR {gr} · {region(m)}')
            if len(lines)==20: break
        e.add_field(name='Résultats (20 maximum)',value='\n'.join(lines)[:1000] or 'Aucun résultat.',inline=False)
        return e
    class DirectoryView(discord.ui.View):
        def __init__(self,uid):
            super().__init__(timeout=300); self.uid=uid; self.platform='Toutes'; self.reg='Toutes'; self.minimum=0
        async def interaction_check(self,i): return i.user.id==self.uid and await allowed(i)
        @discord.ui.select(placeholder='🎮 Filtrer par plateforme',options=[discord.SelectOption(label=x) for x in ('Toutes','PS3','RPCS3')])
        async def platform_select(self,i,select):
            self.platform=select.values[0]; await i18n.edit(i,embed=directory_card(i.guild,self.platform,self.reg,self.minimum),view=self)
        @discord.ui.select(placeholder='🌍 Filtrer par région',options=[discord.SelectOption(label=x) for x in ('Toutes','🇫🇷 FR','🇺🇸 US','🇯🇵 JP')])
        async def region_select(self,i,select):
            self.reg=select.values[0]; await i18n.edit(i,embed=directory_card(i.guild,self.platform,self.reg,self.minimum),view=self)
        @discord.ui.select(placeholder='🏆 GR minimum',options=[discord.SelectOption(label=str(x)) for x in (0,10,20,26,30,31,40,50)])
        async def gr_select(self,i,select):
            self.minimum=int(select.values[0]); await i18n.edit(i,embed=directory_card(i.guild,self.platform,self.reg,self.minimum),view=self)
    def session_visible(i, sid):
        rows=db.execute('SELECT channel_id FROM v3_session_messages WHERE session_id=?',(sid,)).fetchall()
        if not rows:
            s=session(db,sid)
            return bool(s and (i.user.id==s[1] or base.staff(i) or db.execute('SELECT 1 FROM members WHERE sid=? AND uid=?',(sid,i.user.id)).fetchone()))  # Legacy sessions have no known channel.
        for (cid,) in rows:
            ch=i.guild.get_channel(cid)
            if ch and ch.permissions_for(i.user).view_channel: return True
        return False
    def visible_sessions(i):
        rows=db.execute('SELECT id FROM sessions WHERE closed=0 ORDER BY id DESC').fetchall()
        return [r for r in rows if session_visible(i,r[0])][:5]
    def session_card(sid):
        s=session(db,sid)
        if not s: return card('Session introuvable')
        e=card('⚔️ '+safe(s[3]),'🔒 Fermée' if s[6] else ('🟠 Complète' if s[7]>=s[5] else '🟢 Recrutement ouvert'),BLUE)
        meta=session_meta(db,sid)
        hour=f'<t:{meta[0]}:F> · <t:{meta[0]}:R>' if meta and meta[0] else safe(s[4])
        if meta:
            e.add_field(name='🏆 GR minimum',value=str(meta[2]))
            e.add_field(name='🎮 Version déclarée requise',value=safe(meta[3]) or 'Toutes')
        for n,v in [('🎮 Plateforme',s[2]),('🕒 Horaire',hour),('👑 Organisation',f'<@{s[1]}>'),('🤝 Places',f'{s[7]}/{s[5]}')]: e.add_field(name=n,value=v)
        ids=[r[0] for r in db.execute('SELECT uid FROM members WHERE sid=? ORDER BY uid',(sid,))]
        e.add_field(name='Aventuriers inscrits',value='\n'.join(f'<@{uid}>' for uid in ids[:20]) or 'Aucun',inline=False)
        e.set_footer(text=f'⚜️ GeoNet • Session #{sid} • Rebirth')
        return e
    class SessionView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)
            i18n.add_public_buttons(base,self,"session")
        async def act(self,i,action):
            if not await allowed(i): return
            if not i.message or i.message.author.id!=client.user.id: return await i18n.send(i,'Annonce invalide.',ephemeral=True)
            row=db.execute('SELECT session_id FROM v3_session_messages WHERE message_id=? AND channel_id=?',(i.message.id,i.channel_id)).fetchone()
            if not row: return await i18n.send(i,'Annonce non enregistrée.',ephemeral=True)
            sid=row[0]
            text='Annonce actualisée.' if action=='refresh' else change_session(db,sid,i.user.id,action,base.staff(i))
            await i18n.edit(i,embed=session_card(sid),view=closed_view() if session(db,sid)[6] else SessionView())
            await i18n.followup(i,text,ephemeral=True)
        @discord.ui.button(label='Rejoindre',emoji='⚔️',style=discord.ButtonStyle.success,custom_id='wkc:v3:session:join')
        async def join(self,i,button): await self.act(i,'join')
        @discord.ui.button(label='Quitter',emoji='🚪',custom_id='wkc:v3:session:leave')
        async def leave(self,i,button): await self.act(i,'leave')
        @discord.ui.button(label='Fermer',emoji='🔒',style=discord.ButtonStyle.danger,custom_id='wkc:v3:session:close')
        async def close(self,i,button): await self.act(i,'close')
        @discord.ui.button(label='Rappel MP',emoji='🔔',custom_id='wkc:session:reminder')
        async def reminder(self,i,button):
            if not await allowed(i): return
            if not i.message or i.message.author.id!=client.user.id: return await i18n.send(i,'Annonce invalide.',ephemeral=True)
            row=db.execute('SELECT session_id FROM v3_session_messages WHERE message_id=? AND channel_id=?',(i.message.id,i.channel_id)).fetchone()
            if not row or not session_visible(i,row[0]): return await i18n.send(i,'Session inaccessible.',ephemeral=True)
            await i18n.send(i,toggle_reminder(db,row[0],i.user.id),ephemeral=True)
        @discord.ui.button(label='Actualiser',emoji='🔄',custom_id='wkc:v3:session:refresh')
        async def refresh(self,i,button): await self.act(i,'refresh')
    def closed_view():
        return i18n.add_public_buttons(base,discord.ui.View(timeout=None),"closed")
    def roadmap_card():
        e=card('🔥 Projet Rebirth','Statuts renseignés par l’équipe, sans progression inventée.',BLUE)
        for f,s,p in db.execute('SELECT feature,status,proof FROM roadmap ORDER BY id DESC LIMIT 10'):
            e.add_field(name=safe(f)[:250],value=f'**{safe(s)}**\n{safe(p)[:400]}',inline=False)
        if not e.fields: e.add_field(name='Avancement',value='Aucun statut publié.',inline=False)
        return e
    def portal_card():
        e=card('🏰 Bienvenue à Balandor','Le portail officiel des aventuriers GeoNet. Choisis une destination dans le menu.',BLUE)
        e.add_field(name='📜 Registre royal',value='Fiches RPG et annuaire interactif.',inline=True)
        e.add_field(name='⚔️ Tableau des quêtes',value='Organise tes expéditions.',inline=True)
        e.add_field(name='🔥 Rebirth',value='Avancement du projet et entraide.',inline=True)
        return e
    class Portal(discord.ui.View):
        def __init__(self, public=True):
            super().__init__(timeout=None)
            if public: i18n.add_public_buttons(base,self,"portal")
        @discord.ui.select(placeholder='⚜️ Choisir une destination',custom_id='wkc:v3:portal:select',options=[discord.SelectOption(label=n,value=v,emoji=e) for n,v,e in [('Mon espace personnel','personal','⚙️'),('Mon profil','profile','👤'),('Annuaire','directory','🔎'),('Centre multijoueur','sessions','⚔️'),('Bibliothèque de builds','builds','🗡️'),('Distinctions royales','awards','🏆'),('Projet Rebirth','roadmap','🔥'),('Assistance','help','🎫'),('Guide des commandes','guide','📖'),('Encyclopédie','wiki','📚')]])
        async def select(self,i,select):
            if not await allowed(i): return
            val=select.values[0]
            if val=='personal': return await i18n.send(i,embed=dashboard(i.user),view=Personal(i.user.id),ephemeral=True)
            if val=='profile': return await i18n.send(i,**profile_kwargs(db,i.user,profile_card(i.user),i.user.id),view=ProfileView(),ephemeral=True)
            if val=='directory': return await i18n.send(i,embed=directory_card(i.guild),view=DirectoryView(i.user.id),ephemeral=True)
            if val=='builds': return await send_library(base,i)
            if val=='awards': return await send_awards(base,i)
            if val=='wiki':
                from geonet.encyclopedia.rebirth_encyclopedie import send_encyclopedia
                return await send_encyclopedia(base,i)
            if val=='roadmap': return await i18n.send(i,embed=roadmap_card(),ephemeral=True)
            if val=='sessions':
                from geonet.community.rebirth_multijoueur import send_center
                return await send_center(base,i)
            if val=='guide':
                from geonet.core.rebirth_notifications import guide_embed
                return await i18n.send(i,embed=guide_embed(base,i.user),ephemeral=True)
            if val=='help':
                options=[('ouvrir-un-ticket','🎫 Ouvrir un ticket'),('assistance-technique','🆘 Assistance'),('installation-ps3','🎮 PS3'),('installation-rpcs3','💻 RPCS3'),('configuration-geonet','🌐 GeoNet')]
                e=card('🎫 Assistance royale','Consulte les salons accessibles ou utilise /bug pour signaler un problème. Ne partage jamais de données privées.')
            else:
                options=[('armes-et-builds','🗡️ Armes et builds'),('quetes-et-rangs-gr','📜 Quêtes'),('monstres-et-butins','🐉 Butins'),('georama','🏡 Géorama')]
                e=card('📚 Archives royales','Retrouve les guides communautaires dans les forums existants. Les données du jeu restent à vérifier.')
            view=links(base,i.guild,i.user,options)
            await i18n.send(i,embed=e,ephemeral=True,**({'view':view} if view else {}))
    @tree.command(name='portail',description='Ouvrir le portail interactif Rebirth')
    async def portail(i:discord.Interaction): await i18n.send(i,embed=portal_card(),view=Portal(public=False),ephemeral=True)
    @tree.command(name='publier_portail',description='Staff : publier le portail permanent dans ce salon')
    @app_commands.default_permissions(manage_guild=True)
    async def publier(i:discord.Interaction):
        if not i.user.guild_permissions.manage_guild or not isinstance(i.channel,discord.TextChannel) or not i.channel.permissions_for(i.user).send_messages:
            return await i18n.send(i,'Publication réservée à la gestion du serveur, dans un salon textuel accessible.',ephemeral=True)
        await i18n.send(i,embed=portal_card(),view=Portal())
    @tree.command(name='profil',description='Créer ou consulter une fiche joueur RPG')
    async def profil(i:discord.Interaction,joueur:discord.Member=None):
        target = joueur or i.user
        if target.id == i.user.id:
            await i18n.send(i,**profile_kwargs(db,target,profile_card(target),i.user.id), view=ProfileView(), ephemeral=True)
        else:
            # Discord expects an omitted view for read-only profile responses, not None.
            await i18n.send(i,**profile_kwargs(db,target,profile_card(target),i.user.id), ephemeral=True)
    @tree.command(name='disponible',description='Indiquer sa disponibilité et son statut d’entraide')
    @app_commands.choices(entraide=[app_commands.Choice(name=x,value=x) for x in ('Disponible pour aider','Recherche de l’aide','Non renseigné')])
    async def disponible(i:discord.Interaction,disponibilite:str,entraide:app_commands.Choice[str]):
        if not profile(i.user.id): return await i18n.send(i,'Crée d’abord ton profil.',ephemeral=True)
        with db:
            db.execute('''INSERT INTO v3_profile_details(uid,availability,mentor) VALUES(?,?,?) ON CONFLICT(uid) DO UPDATE SET availability=excluded.availability,mentor=excluded.mentor''',(i.user.id,disponibilite[:120],entraide.value))
        await i18n.send(i,**profile_kwargs(db,i.user,profile_card(i.user),i.user.id),ephemeral=True)
    @tree.command(name='joueurs',description='Rechercher des joueurs avec des menus de filtres')
    async def annuaire(i:discord.Interaction): await i18n.send(i,embed=directory_card(i.guild),view=DirectoryView(i.user.id),ephemeral=True)
    def expedition_values(i, plateforme, activite, horaire, places, gr_min, version, notifier):
        """Same validation for slash, form preview and final confirmation."""
        destination = resolve_channel(base, i.guild, 'sessions-coop')
        if not isinstance(destination, discord.TextChannel):
            raise ValueError('Salon de sessions introuvable. Contacte le staff.')
        perm = destination.permissions_for(i.user)
        bot_perm = destination.permissions_for(i.guild.me)
        if not (perm.view_channel and perm.send_messages and perm.read_message_history):
            raise ValueError('Tu ne peux pas publier dans le salon des sessions.')
        if not (bot_perm.view_channel and bot_perm.send_messages and bot_perm.embed_links and bot_perm.read_message_history):
            raise ValueError('Le bot ne dispose pas des accès nécessaires. Contacte le staff.')
        if plateforme not in ('PS3', 'RPCS3') or not 2 <= places <= 6 or not 0 <= gr_min <= 100:
            raise ValueError('Vérifie la plateforme, les places (2–6) et le GR (0–100).')
        p = profile(i.user.id)
        if not p or p[1].upper() != plateforme or p[2] < gr_min:
            raise ValueError('Crée ou actualise ton profil : plateforme et GR doivent correspondre.')
        version = version.strip()
        if len(version)>60 or (version and extra(db,i.user.id)[2].strip().casefold()!=version.casefold()):
            raise ValueError('Renseigne la même version dans /moi (60 caractères maximum).')
        activite = activite.strip()
        if not activite or len(activite)>150:
            raise ValueError('Renseigne une activité (1–150 caractères).')
        stamp = parse_departure(horaire, extra(db,i.user.id)[4])
        role = discord.utils.get(i.guild.roles, name='⚔️ Notifications multi') if notifier else None
        if notifier and (not role or not (role.mentionable or bot_perm.mention_everyone)):
            raise ValueError('Notification du rôle indisponible. Réessaie sans notifier ; aucun droit modifié.')
        if role and db.execute('SELECT 1 FROM rebirth_multi_pings WHERE sent_at>?',(int(time.time())-600,)).fetchone():
            raise ValueError('Un ping multi a déjà été demandé dans les 10 dernières minutes. Réessaie sans notifier.')
        return destination, activite, stamp, version, role

    async def publish_expedition(i, values):
        """Publish exactly one session from a confirmed draft."""
        plateforme, activite, horaire, places, gr_min, version, notifier = values
        if not i.response.is_done() and not await allowed(i): return
        try:
            dest, activite, stamp, version, role = expedition_values(i,*values)
        except ValueError as exc:
            return await i18n.followup(i,str(exc),ephemeral=True) if i.response.is_done() else await i18n.send(i,str(exc),ephemeral=True)
        # Reserve synchronously before the first await to preserve the ping cooldown.
        with db:
            if role: db.execute('INSERT INTO rebirth_multi_pings(sent_at) VALUES(?)',(int(time.time()),))
            sid=db.execute('INSERT INTO sessions(owner,platform,activity,horaire,capacity) VALUES(?,?,?,?,?)',
                (i.user.id,plateforme,activite,f'<t:{stamp}:F>',places)).lastrowid
            db.execute('INSERT INTO members VALUES(?,?)',(sid,i.user.id))
            db.execute('INSERT INTO rebirth_session_meta VALUES(?,?,?,?,?)',(sid,stamp,stamp+6*3600,gr_min,version))
        try:
            if not i.response.is_done():
                await i.response.defer(ephemeral=True,thinking=True)
            mentions=discord.AllowedMentions(roles=[role] if role else False,users=False,everyone=False,replied_user=False)
            msg=await dest.send(content=role.mention if role else None,embed=session_card(sid),view=SessionView(),allowed_mentions=mentions)
            with db: db.execute('INSERT INTO v3_session_messages VALUES(?,?,?)',(msg.id,sid,msg.channel.id))
        except Exception:
            with db: db.execute('UPDATE sessions SET closed=1 WHERE id=?',(sid,))
            logging.exception('Publication de l’expédition #%s impossible',sid)
            if i.response.is_done():
                await i18n.followup(i,'Publication impossible ; session fermée. Consulte les logs.',ephemeral=True)
            else:
                await i18n.send(i,'Publication impossible ; session fermée.',ephemeral=True)
            return
        if getattr(base,'rebirth_refresh_center',None):
            await base.rebirth_refresh_center(i.guild)
        await i18n.followup(i,f'⚔️ Expédition publiée : {msg.jump_url}',ephemeral=True,allowed_mentions=discord.AllowedMentions.none())

    class ExpeditionPreview(discord.ui.View):
        def __init__(self,uid,values):
            super().__init__(timeout=300); self.uid=uid; self.values=values; self.used=False
        async def interaction_check(self,i):
            return i.user.id==self.uid and await allowed(i)
        @discord.ui.button(label='Publier l’expédition',emoji='⚔️',style=discord.ButtonStyle.success)
        async def confirm(self,i,button):
            if self.used: return await i18n.send(i,'Ce formulaire a déjà été traité.',ephemeral=True)
            self.used=True
            self.stop()
            await i18n.edit(i,content='Demande de publication traitée. Résultat ci-dessous.',view=None)
            await publish_expedition(i,self.values)
        @discord.ui.button(label='Annuler',style=discord.ButtonStyle.secondary)
        async def cancel(self,i,button):
            if self.used: return await i18n.send(i,'Ce formulaire a déjà été traité.',ephemeral=True)
            self.used=True; self.stop()
            await i18n.edit(i,content='Expédition annulée. Rien n’a été publié.',embed=None,view=None)

    async def preview_expedition(i, values):
        try:
            dest, activity, stamp, version, role=expedition_values(i,*values)
        except ValueError as exc:
            return await i18n.send(i,str(exc),ephemeral=True)
        platform,_,hour,places,gr,_,_=values
        immediate=hour.strip().casefold() in ('maintenant','now','immédiat','immediat','immediately','今すぐ')
        # Pin a scheduled time at preview: crossing midnight cannot change a confirmed date.
        fixed=(platform,activity,'maintenant' if immediate else f'<t:{stamp}:F>',places,gr,version,bool(role))
        e=card('⚔️ Confirme ton expédition','**'+safe(activity)+'**\nAucun message public ne sera créé avant confirmation.',BLUE)
        for name,value in [('🎮 Plateforme',platform),('🕒 Départ','Maintenant' if immediate else f'<t:{stamp}:F> · <t:{stamp}:R>'),('👥 Places',str(places)),('🏆 GR minimum',str(gr)),('🎮 Version',safe(version) or 'Toutes'),('🔔 Notification','Oui' if role else 'Non')]:
            e.add_field(name=name,value=value)
        await i18n.send(i,embed=e,view=ExpeditionPreview(i.user.id,fixed),ephemeral=True,allowed_mentions=discord.AllowedMentions.none())

    class ExpeditionModal(discord.ui.Modal,title='⚔️ Organiser une expédition'):
        def __init__(self,uid,platform,day,places,notifier):
            super().__init__(timeout=300); self.uid=uid; self.platform=platform; self.day=day; self.places=places; self.notifier=notifier
            self.activity=discord.ui.TextInput(label='Activité / quête',placeholder='Farm Vellgander',max_length=150)
            self.add_item(self.activity)
            if day=='other':
                self.date=discord.ui.TextInput(label='Date (JJ/MM/AAAA)',placeholder='15/12/2026',max_length=10)
                self.add_item(self.date)
            if day!='now':
                self.hour=discord.ui.TextInput(label='Heure locale (21h30 ou 21:30)',placeholder='21h30',max_length=12)
                self.add_item(self.hour)
            self.gr=discord.ui.TextInput(label='GR minimum (0–100)',default='0',max_length=3)
            self.version=discord.ui.TextInput(label='Version requise (facultatif)',placeholder='JAP 1.15',required=False,max_length=60)
            self.add_item(self.gr); self.add_item(self.version)
        async def on_submit(self,i):
            if i.user.id!=self.uid or not await allowed(i): return
            try:
                gr=int(self.gr.value)
            except ValueError:
                return await i18n.send(i,'GR : indique un nombre de 0 à 100. Rouvre le formulaire.',ephemeral=True)
            hour='maintenant' if self.day=='now' else ((self.date.value+' ') if self.day=='other' else ('demain ' if self.day=='tomorrow' else ''))+self.hour.value
            await preview_expedition(i,(self.platform,self.activity.value,hour,self.places,gr,self.version.value,self.notifier))

    class ExpeditionSetup(discord.ui.View):
        def __init__(self,uid,platform):
            super().__init__(timeout=300); self.uid=uid; self.platform=platform; self.day='today'; self.places=6; self.notifier=False
            self.platform_select.options=[discord.SelectOption(label=x,value=x,default=x==platform) for x in ('PS3','RPCS3')]
        async def interaction_check(self,i): return i.user.id==self.uid and await allowed(i)
        def embed(self):
            e=card('⚔️ Prépare ton expédition','Choisis les paramètres puis clique sur Continuer.\nLe fuseau de `/moi` est utilisé (Europe/Paris par défaut).',BLUE)
            e.add_field(name='🎮 Plateforme',value=self.platform)
            e.add_field(name='📅 Départ',value={'now':'Maintenant','today':'Aujourd’hui','tomorrow':'Demain','other':'Autre date'}[self.day])
            e.add_field(name='👥 Places',value=str(self.places))
            e.add_field(name='🔔 Notification multi',value='Oui' if self.notifier else 'Non')
            return e
        @discord.ui.select(placeholder='🎮 Plateforme',options=[discord.SelectOption(label=x) for x in ('PS3','RPCS3')],row=0)
        async def platform_select(self,i,select):
            self.platform=select.values[0]
            for option in select.options: option.default=option.value==self.platform
            await i18n.edit(i,embed=self.embed(),view=self)
        @discord.ui.select(placeholder='📅 Jour de départ',options=[discord.SelectOption(label=l,value=v,default=v=='today') for l,v in [('Maintenant','now'),('Aujourd’hui','today'),('Demain','tomorrow'),('Autre date','other')]],row=1)
        async def day_select(self,i,select):
            self.day=select.values[0]
            for option in select.options: option.default=option.value==self.day
            await i18n.edit(i,embed=self.embed(),view=self)
        @discord.ui.select(placeholder='👥 Nombre de places',options=[discord.SelectOption(label=str(x),value=str(x),default=x==6) for x in range(2,7)],row=2)
        async def places_select(self,i,select):
            self.places=int(select.values[0])
            for option in select.options: option.default=option.value==str(self.places)
            await i18n.edit(i,embed=self.embed(),view=self)
        @discord.ui.button(label='Notification multi : non',emoji='🔔',row=3)
        async def ping(self,i,button):
            self.notifier=not self.notifier; button.label='Notification multi : '+('oui' if self.notifier else 'non')
            await i18n.edit(i,embed=self.embed(),view=self)
        @discord.ui.button(label='Continuer',style=discord.ButtonStyle.primary,row=3)
        async def proceed(self,i,button):
            await i18n.modal(i,ExpeditionModal(self.uid,self.platform,self.day,self.places,self.notifier))
        @discord.ui.button(label='Annuler',row=3)
        async def cancel(self,i,button):
            self.stop(); await i18n.edit(i,content='Création annulée.',embed=None,view=None)

    async def open_expedition(i):
        if not await allowed(i): return
        dest=resolve_channel(base,i.guild,'sessions-coop')
        if not isinstance(dest,discord.TextChannel) or not dest.permissions_for(i.user).view_channel or not dest.permissions_for(i.user).send_messages:
            return await i18n.send(i,'Le salon des sessions n’est pas accessible en écriture.',ephemeral=True)
        p=profile(i.user.id)
        if not p: return await i18n.send(i,'Crée d’abord ton profil avec `/profil`.',ephemeral=True)
        view=ExpeditionSetup(i.user.id,p[1].upper())
        await i18n.send(i,embed=view.embed(),view=view,ephemeral=True)
    base.rebirth_open_expedition=open_expedition

    @tree.command(name='groupe',description='Préparer une expédition interactive dans le salon des sessions')
    @app_commands.describe(horaire='Maintenant, 21h30, demain 21:30, date complète ou horodatage Discord', version='Version déclarée requise, facultative', notifier='Notifier le rôle multi existant (facultatif)')
    @app_commands.choices(plateforme=[app_commands.Choice(name=x,value=x) for x in ('PS3','RPCS3')])
    async def expedition(i:discord.Interaction,plateforme:app_commands.Choice[str],activite:str,horaire:str,places:app_commands.Range[int,2,6],gr_min:app_commands.Range[int,0,100]=0,version:str='',notifier:bool=False):
        if not await allowed(i): return
        dest=resolve_channel(base,i.guild,'sessions-coop')
        if not isinstance(dest,discord.TextChannel) or i.channel_id!=dest.id:
            return await i18n.send(i,'Utilise `/groupe` dans le salon des sessions, ou le bouton du centre multijoueur.',ephemeral=True)
        await preview_expedition(i,(plateforme.value,activite,horaire,places,gr_min,version,notifier))
    @tree.command(name='roadmap',description='Consulter la feuille de route avec des embeds')
    async def roadmap(i:discord.Interaction): await i18n.send(i,embed=roadmap_card(),ephemeral=True)
    @tree.command(name='roadmap_maj',description='Équipe projet : publier un état documenté')
    @app_commands.choices(statut=[app_commands.Choice(name=x,value=x) for x in ('Identifié','Analyse','En cours','En test','Validé','Bloqué')])
    async def roadmap_maj(i:discord.Interaction,fonctionnalite:str,statut:app_commands.Choice[str],preuve:str):
        if not (i.user.guild_permissions.manage_guild or base.has_any(i.user,base.ROADMAP)):
            return await i18n.send(i,'Réservé aux responsables projet.',ephemeral=True)
        f=fonctionnalite.strip()[:100]; proof=preuve.strip()[:300]
        if not f or not proof: return await i18n.send(i,'Fonctionnalité et preuve obligatoires.',ephemeral=True)
        with db:
            db.execute('DELETE FROM roadmap WHERE feature=?',(f,))
            db.execute('INSERT INTO roadmap(feature,status,proof) VALUES(?,?,?)',(f,statut.value,proof))
        await i18n.send(i,'État publié.',embed=roadmap_card(),ephemeral=True)
    @tree.command(name='export',description='Gestion serveur : exporter la configuration sans messages ni secrets')
    @app_commands.default_permissions(manage_guild=True)
    async def export(i:discord.Interaction):
        if not i.user.guild_permissions.manage_guild: return await i18n.send(i,'Réservé à la gestion du serveur.',ephemeral=True)
        g=i.guild
        data={'guild_id':str(g.id),'created_at':datetime.now(timezone.utc).isoformat(),'roles':[{'id':str(r.id),'name':r.name,'position':r.position,'color':r.color.value,'permissions':r.permissions.value,'managed':r.managed} for r in g.roles], 'channels':[],'reactions':{'roles':base.REACTIONS,'regions':base.COUNTRY_REACTIONS}}
        for ch in g.channels:
            data['channels'].append({'id':str(ch.id),'name':ch.name,'type':str(ch.type),'position':ch.position,'category_id':str(ch.category_id) if getattr(ch,'category_id',None) else None,'topic':getattr(ch,'topic',None),'overwrites':[{'id':str(k.id),'type':'role' if isinstance(k,discord.Role) else 'member','allow':v.pair()[0].value,'deny':v.pair()[1].value} for k,v in ch.overwrites.items()]})
        for table in ('reaction_panel','country_panel'):
            row=db.execute(f'SELECT channel_id,message_id FROM {table} WHERE guild_id=?',(g.id,)).fetchone()
            data[table]=[str(x) for x in row] if row else None
        raw=json.dumps(data,ensure_ascii=False,indent=2).encode()
        await i18n.send(i,'Export privé de la configuration (identifiants et droits inclus). Ne publie pas ce fichier sur GitHub.',file=discord.File(io.BytesIO(raw),filename='configuration_serveur.json'),ephemeral=True)
    @tree.command(name='sessions',description='Consulter les expéditions ouvertes')
    async def sessions(i:discord.Interaction):
        rows=visible_sessions(i)
        await i18n.send(i,embeds=[session_card(r[0]) for r in rows] or [card('⚔️ Expéditions','Aucune session ouverte. /groupe pour en créer une.')],ephemeral=True)
    async def session_action(i, sid, action):
        if not session_visible(i,sid):
            return await i18n.send(i,'Session inaccessible.',ephemeral=True)
        result=change_session(db,sid,i.user.id,action,base.staff(i))
        await i18n.send(i,result,ephemeral=True)
        # Refresh only the matching existing bot announcement, never a third-party message.
        for mid,cid in db.execute('SELECT message_id,channel_id FROM v3_session_messages WHERE session_id=?',(sid,)).fetchall():
            ch=i.guild.get_channel(cid)
            if not isinstance(ch,discord.TextChannel) or not ch.permissions_for(i.user).view_channel: continue
            try:
                msg=await ch.fetch_message(mid)
                if msg.author.id==client.user.id:
                    await msg.edit(embed=session_card(sid),view=closed_view() if session(db,sid)[6] else SessionView())
            except discord.HTTPException: pass
    @tree.command(name='rejoindre',description='Rejoindre une expédition par son numéro')
    async def rejoindre(i:discord.Interaction,id:int): await session_action(i,id,'join')
    @tree.command(name='quitter',description='Quitter une expédition par son numéro')
    async def quitter(i:discord.Interaction,id:int): await session_action(i,id,'leave')
    @tree.command(name='fermer',description='Fermer une expédition par son numéro')
    async def fermer(i:discord.Interaction,id:int): await session_action(i,id,'close')
    with db:
        db.execute('CREATE TABLE IF NOT EXISTS rebirth_closed_announcements(message_id INTEGER PRIMARY KEY)')
        db.execute('CREATE TABLE IF NOT EXISTS rebirth_multi_pings(sent_at INTEGER NOT NULL)')
        db.execute('DELETE FROM rebirth_multi_pings WHERE sent_at<?',(int(time.time())-600,))
    async def expiration_worker():
        while not client.is_closed():
            try:
                expire_sessions(db)
                g=client.get_guild(base.GID)
                if g:
                    for sid,uid,stamp in due_reminders(db):
                        member=g.get_member(uid)
                        channels=db.execute('SELECT channel_id FROM v3_session_messages WHERE session_id=?',(sid,)).fetchall()
                        ch=next((c for cid, in channels if (c:=g.get_channel(cid)) and member and c.permissions_for(member).view_channel),None)
                        if not member or member.bot or not ch or not (member.guild_permissions.manage_guild or base.has_any(member,[base.MEMBER]+base.MOD+base.PROJECT+[base.ORDER[7]])):
                            continue
                        if not claim_reminder(db,sid,uid): continue
                        try:
                            await i18n.dm(member,embed=card('🔔 Ton expédition approche',f'Session #{sid} — départ <t:{stamp}:R> ( <t:{stamp}:F> ).\nRetrouve ton annonce dans {ch.mention}.'),allowed_mentions=discord.AllowedMentions.none())
                        except discord.HTTPException:
                            finish_reminder(db,sid,uid,'failed')
                        else:
                            finish_reminder(db,sid,uid,'sent')
                    rows=db.execute("""SELECT m.message_id,m.channel_id,m.session_id FROM v3_session_messages m
                        JOIN sessions s ON s.id=m.session_id WHERE s.closed=1 AND NOT EXISTS
                        (SELECT 1 FROM rebirth_closed_announcements c WHERE c.message_id=m.message_id) LIMIT 30""").fetchall()
                    for mid,cid,sid in rows:
                        ch=g.get_channel(cid)
                        if not isinstance(ch,discord.TextChannel): continue
                        try:
                            msg=await ch.fetch_message(mid)
                            if msg.author.id==client.user.id:
                                await msg.edit(embed=session_card(sid),view=closed_view())
                            with db: db.execute('INSERT OR IGNORE INTO rebirth_closed_announcements VALUES(?)',(mid,))
                        except discord.NotFound:
                            with db: db.execute('INSERT OR IGNORE INTO rebirth_closed_announcements VALUES(?)',(mid,))
                        except discord.HTTPException:
                            logging.getLogger(__name__).warning('Annonce %s non actualisée',mid)
            except Exception:
                logging.getLogger(__name__).exception('Contrôle des expirations')
            await asyncio.sleep(60)
    # Register all persistent views before connecting. Legacy on_ready registers Welcome/Ticket and syncs all commands.
    client.add_view(Portal()); client.add_view(ProfileView()); client.add_view(SessionView())
    i18n.register_public("portal",Portal)
    i18n.register_public("session",SessionView)
    client.add_view(closed_view())
    i18n.register_public("closed",closed_view)
    print('Rebirth : interfaces et commandes enregistrées ; synchronisation Discord au démarrage.',flush=True)

    return expiration_worker
