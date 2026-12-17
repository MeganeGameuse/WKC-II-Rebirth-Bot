"""Player experience: additive data, read-only administration, no server reconfiguration."""
import io
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import discord
import geonet.localization.rebirth_i18n as i18n
from discord import app_commands
from geonet.core.rebirth_v3_storage import backup
from geonet.localization.rebirth_langues_data import migrate_preferences, preferred

MAX_IMAGE = 2 * 1024 * 1024
REGIONS = ('FR','US','JP')

def migrate(db):
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_player_extra (
          uid INTEGER PRIMARY KEY, secondary TEXT NOT NULL DEFAULT '',
          reincarnations INTEGER, game_version TEXT NOT NULL DEFAULT '',
          biography TEXT NOT NULL DEFAULT '', timezone TEXT NOT NULL DEFAULT '',
          language TEXT NOT NULL DEFAULT 'FR', private INTEGER NOT NULL DEFAULT 0,
          avatar BLOB, avatar_ext TEXT)''')
        db.execute('''CREATE TRIGGER IF NOT EXISTS rebirth_player_cleanup AFTER DELETE ON profiles
          BEGIN DELETE FROM rebirth_player_extra WHERE uid=OLD.uid; END''')
    migrate_preferences(db)

def extra(db, uid):
    row = db.execute('SELECT secondary,reincarnations,game_version,biography,timezone,language,private,avatar,avatar_ext FROM rebirth_player_extra WHERE uid=?',(uid,)).fetchone()
    return row or ('',None,'','','','FR',0,None,None)

def private(db, uid):
    return bool(extra(db,uid)[6])

def update_details(db,uid,secondary,reincarnations,version,bio):
    with db:
        db.execute('''INSERT INTO rebirth_player_extra(uid,secondary,reincarnations,game_version,biography) VALUES(?,?,?,?,?)
        ON CONFLICT(uid) DO UPDATE SET secondary=excluded.secondary,reincarnations=excluded.reincarnations,game_version=excluded.game_version,biography=excluded.biography''',(uid,secondary,reincarnations,version,bio))

def update_preferences(db,uid,tz,language,hidden):
    with db:
        db.execute('''INSERT INTO rebirth_player_extra(uid,timezone,language,private,language_explicit) VALUES(?,?,?,?,1)
        ON CONFLICT(uid) DO UPDATE SET timezone=excluded.timezone,language=excluded.language,private=excluded.private,language_explicit=1''',(uid,tz,language,int(hidden)))

def image_type(data):
    if len(data)>MAX_IMAGE: return None
    if data.startswith(b'\x89PNG\r\n\x1a\n') and data[12:16]==b'IHDR': return 'png'
    if data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'): return 'jpg'
    if data[:4]==b'RIFF' and data[8:12]==b'WEBP': return 'webp'
    return None

def set_avatar(db,uid,data,ext):
    with db:
        db.execute('''INSERT INTO rebirth_player_extra(uid,avatar,avatar_ext) VALUES(?,?,?)
        ON CONFLICT(uid) DO UPDATE SET avatar=excluded.avatar,avatar_ext=excluded.avatar_ext''',(uid,data,ext))

def profile_kwargs(db, member, embed, viewer_id):
    """Use actual persisted attachment, never expiring URLs; hide private data from others."""
    if viewer_id != member.id and private(db,member.id):
        return {'embed': discord.Embed(title='📜 Profil privé', description='Cet aventurier a choisi de masquer sa fiche.',colour=0x203C61)}
    x=extra(db,member.id)
    if not db.execute('SELECT 1 FROM profiles WHERE uid=?',(member.id,)).fetchone(): return {'embed':embed}
    for name,value in [('⚔️ Arme secondaire',x[0]),('🔄 Réincarnations',x[1]),('🎮 Version du jeu',x[2]),('🕒 Fuseau horaire',x[4])]:
        if value is not None and value!='': embed.add_field(name=name,value=discord.utils.escape_markdown(str(value))[:1024],inline=True)
    if x[3]: embed.add_field(name='📜 Présentation',value=discord.utils.escape_markdown(x[3])[:1000],inline=False)
    if viewer_id==member.id and x[6]: embed.add_field(name='🔒 Confidentialité',value='Profil privé, absent de l’annuaire.',inline=False)
    from geonet.community.rebirth_distinctions import add_profile_badges
    add_profile_badges(db,member,embed,viewer_id)
    if x[7] and x[8] in ('png','jpg','webp'):
        name='avatar.'+x[8]; embed.set_thumbnail(url='attachment://'+name)
        return {'embed':embed,'file':discord.File(io.BytesIO(x[7]),filename=name)}
    return {'embed':embed}

def install(base, card, profile, profile_card, ProfileView):
    db, tree = base.db, base.tree
    migrate(db)
    async def allowed(i): return await tree.interaction_check(i)
    def exists(uid): return profile(uid) is not None
    async def require_profile(i):
        if exists(i.user.id): return True
        await i18n.send(i,'Crée d’abord ta fiche avec /profil.',ephemeral=True); return False
    class Details(discord.ui.Modal,title='⚔️ Informations du personnage'):
        def __init__(self,uid):
            super().__init__(timeout=300); self.uid=uid; x=extra(db,uid)
            self.weapon=discord.ui.TextInput(label='Arme secondaire',required=False,max_length=100,default=x[0] or None)
            self.reinc=discord.ui.TextInput(label='Réincarnations (nombre)',required=False,max_length=3,default=str(x[1]) if x[1] is not None else None)
            self.version=discord.ui.TextInput(label='Version du jeu (ex. JAP 1.15)',required=False,max_length=60,default=x[2] or None)
            self.bio=discord.ui.TextInput(label='Présentation personnelle',required=False,max_length=700,style=discord.TextStyle.paragraph,default=x[3] or None)
            for field in (self.weapon,self.reinc,self.version,self.bio): self.add_item(field)
        async def on_submit(self,i):
            if i.user.id!=self.uid or not await allowed(i) or not await require_profile(i): return
            try:
                n=int(self.reinc.value) if self.reinc.value.strip() else None
                if n is not None and not 0<=n<=999: raise ValueError
            except ValueError: return await i18n.send(i,'Entre un nombre entier positif ou laisse vide.',ephemeral=True)
            update_details(db,self.uid,self.weapon.value.strip(),n,self.version.value.strip(),self.bio.value.strip())
            await i18n.send(i,'Informations enregistrées.',**profile_kwargs(db,i.user,profile_card(i.user),i.user.id),ephemeral=True)
    class Preferences(discord.ui.Modal,title='⚙️ Préférences personnelles'):
        def __init__(self,uid,language=None):
            super().__init__(timeout=300); self.uid=uid; x=extra(db,uid)
            self.tz=discord.ui.TextInput(label='Fuseau horaire (ex. Europe/Paris)',required=False,max_length=60,default=x[4] or None)
            self.lang=discord.ui.TextInput(label='Langue souhaitée : FR, US ou JP',max_length=2,default=language or x[5])
            self.visibility=discord.ui.TextInput(label='Visibilité : public ou prive',max_length=6,default='prive' if x[6] else 'public')
            for field in (self.tz,self.lang,self.visibility): self.add_item(field)
        async def on_submit(self,i):
            if i.user.id!=self.uid or not await allowed(i) or not await require_profile(i): return
            lang=self.lang.value.strip().upper(); vis=self.visibility.value.strip().lower().replace('é','e')
            if lang not in REGIONS or vis not in ('public','prive'): return await i18n.send(i,'Langue : FR, US ou JP ; visibilité : public ou prive.',ephemeral=True)
            tz=self.tz.value.strip()
            if tz:
                try: ZoneInfo(tz)
                except (KeyError,ValueError): return await i18n.send(i,'Fuseau invalide. Exemples : Europe/Paris, America/New_York, Asia/Tokyo.',ephemeral=True)
            update_preferences(db,self.uid,tz,lang,vis=='prive')
            await i18n.send(i,'Préférences enregistrées. Ta langue est utilisée pour la lecture des posts multilingues. Aucun rôle Discord n’a changé.',ephemeral=True)
    def dashboard(member):
        e=card('⚜️ Mon espace aventurier','Retrouve tes outils dans le menu déroulant.',0x203C61)
        e.set_thumbnail(url=member.display_avatar.url)
        e.add_field(name='👤 Personnage',value='Fiche, armes, version, avatar et présentation',inline=False)
        e.add_field(name='⚔️ Aventures',value='Mes sessions et inscriptions',inline=False)
        e.add_field(name='🗡️ Mes builds',value='Créations et favoris dans les Archives royales',inline=False)
        e.add_field(name='🏆 Mes distinctions',value='Récompenses et progression communautaire',inline=False)
        e.add_field(name='⚙️ Préférences',value='Visibilité, langue souhaitée, fuseau et MP',inline=False)
        return e
    class Personal(discord.ui.View):
        def __init__(self,uid): super().__init__(timeout=300); self.uid=uid
        async def interaction_check(self,i): return i.user.id==self.uid and await allowed(i)
        @discord.ui.select(placeholder='Choisir une rubrique',options=[discord.SelectOption(label=n,value=v,emoji=e) for n,v,e in [('Ma fiche','profile','👤'),('Informations avancées','details','⚔️'),('Mon avatar','avatar','📸'),('Mes expéditions','sessions','📜'),('Mes builds','builds','🗡️'),('Mes favoris','favorites','⭐'),('Mes distinctions','awards','🏆'),('Mes préférences','preferences','⚙️'),('Mes notifications','notifications','✉️')]])
        async def select(self,i,menu):
            val=menu.values[0]
            if val in ('builds','favorites'):
                from geonet.community.rebirth_builds import send_library
                return await send_library(base,i,'mine' if val=='builds' else 'favorites')
            if val=='awards':
                from geonet.community.rebirth_distinctions import send_awards
                return await send_awards(base,i)
            if val=='profile': return await i18n.send(i,**profile_kwargs(db,i.user,profile_card(i.user),i.user.id),view=ProfileView(),ephemeral=True)
            if val=='details' or val=='preferences':
                if not await require_profile(i): return
                return await i18n.modal(i,Details(self.uid) if val=='details' else Preferences(self.uid,preferred(db,self.uid,[r.id for r in i.user.roles],i.locale)))
            if val=='avatar': return await i18n.send(i,'Utilise `/avatar` avec une capture PNG, JPG ou WebP de 2 Mo maximum. `/avatar retirer:True` la supprime.',ephemeral=True)
            if val=='notifications': return await i18n.send(i,'Utilise `/notifications` pour gérer tes MP et `/guide` pour demander le guide.',ephemeral=True)
            rows=db.execute('''SELECT DISTINCT s.id,s.activity,s.horaire,s.closed FROM sessions s LEFT JOIN members m ON s.id=m.sid WHERE s.owner=? OR m.uid=? ORDER BY s.id DESC LIMIT 10''',(self.uid,self.uid)).fetchall()
            e=card('📜 Mes expéditions','Les dix dernières sessions auxquelles tu es inscrit ou que tu organises.',0x203C61)
            for sid,activity,horaire,closed in rows:
                # Session metadata must not be surfaced from a channel the member can no longer view.
                chans=db.execute('SELECT channel_id FROM v3_session_messages WHERE session_id=?',(sid,)).fetchall()
                if chans and not any((ch:=i.guild.get_channel(cid)) and ch.permissions_for(i.user).view_channel for cid, in chans): continue
                e.add_field(name=f'#{sid} · {discord.utils.escape_markdown(activity)[:180]}',value=f'{discord.utils.escape_markdown(horaire)[:100]} · '+('Fermée' if closed else 'Ouverte'),inline=False)
            if not e.fields: e.add_field(name='Aucune expédition accessible',value='Utilise /groupe pour en créer une.',inline=False)
            await i18n.send(i,embed=e,ephemeral=True)
    @tree.command(name='moi',description='Ouvrir mon espace personnel GeoNet')
    async def moi(i:discord.Interaction): await i18n.send(i,embed=dashboard(i.user),view=Personal(i.user.id),ephemeral=True)
    @tree.command(name='avatar',description='Ajouter ou retirer une capture de mon personnage')
    async def avatar(i:discord.Interaction, image:discord.Attachment=None, retirer:bool=False):
        if not await require_profile(i): return
        if (image is None)==(not retirer): return await i18n.send(i,'Choisis une image OU retirer:True.',ephemeral=True)
        if retirer:
            set_avatar(db,i.user.id,None,None); return await i18n.send(i,'Capture retirée.',ephemeral=True)
        if image.size>MAX_IMAGE: return await i18n.send(i,'Image trop volumineuse (2 Mo maximum).',ephemeral=True)
        await i.response.defer(ephemeral=True)
        try: data=await image.read()
        except discord.HTTPException: return await i18n.followup(i,'Téléchargement de la capture impossible.',ephemeral=True)
        ext=image_type(data)
        if not ext: return await i18n.followup(i,'Fichier non reconnu : PNG, JPG ou WebP uniquement.',ephemeral=True)
        if not exists(i.user.id): return await i18n.followup(i,'Ton profil n’existe plus.',ephemeral=True)
        set_avatar(db,i.user.id,data,ext)
        await i18n.followup(i,'Capture enregistrée.',**profile_kwargs(db,i.user,profile_card(i.user),i.user.id),ephemeral=True)
    @tree.command(name='audit',description='Gestion serveur : contrôler les rôles sans rien modifier')
    @app_commands.default_permissions(manage_guild=True)
    async def audit(i:discord.Interaction):
        if not i.user.guild_permissions.manage_guild: return await i18n.send(i,'Réservé à la gestion du serveur.',ephemeral=True)
        await i.response.defer(ephemeral=True)
        g=i.guild; roles=await g.fetch_roles(); byname={}
        for r in roles: byname.setdefault(r.name,[]).append(r)
        issues=[]; mapped=[]
        for name in base.ORDER:
            found=byname.get(name,[])
            if len(found)!=1: issues.append(f'{name} : {len(found)} rôle(s)'); continue
            r=found[0]; mapped.append(r)
            if r.permissions.value!=base.desired_permissions(name).value: issues.append(f'{name} : droits différents de la référence historique')
        # Role comparison uses Discord's hierarchy comparator, including tied positions.
        if any(a<=b for a,b in zip(mapped,mapped[1:])): issues.append('Hiérarchie différente de la référence historique.')
        for table,mapping in [('reaction_panel',base.REACTIONS),('country_panel',base.COUNTRY_REACTIONS)]:
            row=db.execute(f'SELECT channel_id,message_id FROM {table} WHERE guild_id=?',(g.id,)).fetchone()
            ch=g.get_channel(row[0]) if row else None
            if not ch or not isinstance(ch,discord.TextChannel): issues.append(f'{table} : panneau non localisé'); continue
            if not ch.permissions_for(i.user).view_channel: issues.append(f'{table} : panneau inaccessible à cet administrateur'); continue
            try:
                msg=await ch.fetch_message(row[1]); emojis={str(r.emoji) for r in msg.reactions}
                missing=set(mapping)-emojis
                if missing: issues.append(f'{table} : réactions manquantes '+', '.join(sorted(missing)))
                if not base.client.user or msg.author.id!=base.client.user.id: issues.append(f'{table} : auteur différent du bot')
                for emoji,name in mapping.items():
                    if len(byname.get(name,[]))!=1: issues.append(f'{emoji} → {name} : rôle absent ou ambigu')
            except discord.HTTPException: issues.append(f'{table} : lecture Discord impossible')
        e=card('🛡️ Audit en lecture seule','Comparaison à la référence historique, pas une demande de correction. Tes personnalisations restent intactes.',0x203C61)
        e.add_field(name='Rôles et panneaux',value=('\n'.join(issues)[:1000] or 'Aucun écart détecté sur ces contrôles.'),inline=False)
        e.add_field(name='Permissions des salons',value='Utilise /export pour comparer les droits réels et identifier les personnalisations. Aucun droit n’est modifié.',inline=False)
        if len('\n'.join(issues))>1000: e.add_field(name='Rapport',value='Liste abrégée ; /export donne la configuration complète.',inline=False)
        await i18n.followup(i,embed=e,ephemeral=True)
    @tree.command(name='backup',description='Gestion serveur : sauvegarder SQLite sur le volume persistant')
    @app_commands.default_permissions(manage_guild=True)
    async def sauvegarde(i:discord.Interaction):
        if not i.user.guild_permissions.manage_guild: return await i18n.send(i,'Réservé à la gestion du serveur.',ephemeral=True)
        await i.response.defer(ephemeral=True)
        import asyncio
        try:
            path=Path(db.execute('PRAGMA database_list').fetchone()[2]); saved=await asyncio.to_thread(backup,path)
        except Exception:
            return await i18n.followup(i,'Sauvegarde impossible ; consulte les logs et le volume Railway.',ephemeral=True)
        await i18n.followup(i,f'Sauvegarde manuelle conservée sur le volume : `{saved.name}`. Aucun fichier privé envoyé sur Discord.',ephemeral=True)
    return Details, Preferences, Personal, dashboard
