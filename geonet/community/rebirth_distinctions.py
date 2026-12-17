"""Private Discord achievement registry, with virtual badges on visible profiles."""
import discord
import geonet.localization.rebirth_i18n as i18n
from discord import app_commands
import geonet.community.rebirth_distinctions_data as data


def is_private(db, uid):
    row=db.execute('SELECT private FROM rebirth_player_extra WHERE uid=?',(uid,)).fetchone()
    return bool(row and row[0])


def session_channel(db, guild, viewer):
    # Only use the designated board channel if the viewer may see its history.
    row=db.execute('SELECT channel_id FROM rebirth_multi_board WHERE guild_id=?',(guild.id,)).fetchone()
    ch=guild.get_channel(row[0]) if row else None
    if ch is None or viewer is None: return None
    perm=ch.permissions_for(viewer)
    return ch.id if perm.view_channel and perm.read_message_history else None


def add_profile_badges(db, member, embed, viewer_id):
    guild=getattr(member,'guild',None)
    if guild is None or (viewer_id!=member.id and is_private(db,member.id)): return
    viewer=member if viewer_id==member.id else guild.get_member(viewer_id)
    badges=data.earned(db,guild.id,member.id,session_channel(db,guild,viewer))
    if badges:
        embed.add_field(name='🏆 Distinctions communautaires',value='\n'.join(f'{emoji} {name}' for emoji,name in badges),inline=False)


def registry(base,i,target,mode='earned'):
    db=base.db; own=target.id==i.user.id
    e=discord.Embed(title='🏆 Registre royal des distinctions',colour=0xD4AF37)
    e.set_footer(text='⚜️ REBIRTH • Récompenses virtuelles, aucun privilège Discord')
    if (not own and is_private(db,target.id)) or not data.has_profile(db,target.id):
        e.description='Profil privé ou non créé.'
        return e
    channel=session_channel(db,i.guild,i.user)
    p=data.progress(db,i.guild.id,target.id,channel)
    awards=data.manual_awards(db,i.guild.id,target.id)
    current=data.earned(db,i.guild.id,target.id,channel)
    e.set_thumbnail(url=target.display_avatar.url)
    e.description=f'**{discord.utils.escape_markdown(target.display_name)}** • {len(current)} distinction(s) visible(s).'
    if mode=='earned':
        e.add_field(name='🎖️ Récompenses obtenues',value='\n'.join(f'{em} **{n}**' for em,n in current) or 'Aucune pour le moment.',inline=False)
        if own and awards:
            lines=[f'{data.MANUAL[k][0]} **{data.MANUAL[k][1]}** — {discord.utils.escape_markdown(v[0])[:100]}' for k,v in awards.items()]
            # Split instead of exceeding Discord's field limit.
            for j in range(0,len(lines),4):
                e.add_field(name='📜 Motifs du staff (privés)',value='\n'.join(lines[j:j+4]),inline=False)
    elif mode=='progress':
        for _,emoji,name,description,metric,goal in data.AUTO:
            n=min(p[metric],goal)
            if metric=='sessions' and channel is None:
                value=description+'\nProgression indisponible : salon de référence non accessible.'
            else:
                value=f'{description}\n'+('🟨'*n+'⬛'*(goal-n))+f' **{n}/{goal}**'
            e.add_field(name=f'{emoji} {name}',value=value,inline=False)
        e.add_field(name='ℹ️ Calcul',value='Les distinctions automatiques reflètent les données actuellement présentes. Un build redevenu privé ne compte plus. Une annonce ne prouve pas une victoire en jeu.',inline=False)
    else:
        for code,(emoji,name,description) in data.MANUAL.items():
            e.add_field(name=f'{emoji} {name}',value=description+' • '+('Obtenue' if code in awards else 'Sur validation du staff'),inline=False)
    return e


async def allowed(base,i,uid=None):
    if i.guild_id!=base.GID or (uid is not None and i.user.id!=uid):
        if not i.response.is_done(): await i18n.send(i,'Interface non accessible.',ephemeral=True)
        return False
    return await base.tree.interaction_check(i)


class AwardsView(discord.ui.View):
    def __init__(self,base,uid,target):
        super().__init__(timeout=300); self.base=base; self.uid=uid; self.target=target
    async def interaction_check(self,i): return await allowed(self.base,i,self.uid)
    async def show(self,i,mode):
        await i18n.edit(i,embed=registry(self.base,i,self.target,mode),view=self)
    @discord.ui.button(label='Mes distinctions',emoji='🏆',style=discord.ButtonStyle.primary)
    async def earned(self,i,button): await self.show(i,'earned')
    @discord.ui.button(label='Progression',emoji='📊')
    async def progress(self,i,button): await self.show(i,'progress')
    @discord.ui.button(label='Distinctions du staff',emoji='👑')
    async def manual(self,i,button): await self.show(i,'manual')


async def send_awards(base,i,target=None):
    if not await allowed(base,i): return
    target=target or i.user
    own=target.id==i.user.id
    # The progress interface is personal; another player sees only earned, public badges.
    kwargs={'view':AwardsView(base,i.user.id,target)} if own else {}
    await i18n.send(i,embed=registry(base,i,target),ephemeral=True,**kwargs)


def install(base):
    data.migrate(base.db)
    tree=base.tree
    @tree.command(name='distinctions',description='Consulter ses récompenses et sa progression communautaire')
    @app_commands.describe(joueur='Consulter les distinctions publiques d’un autre joueur')
    async def distinctions(i:discord.Interaction,joueur:discord.Member=None):
        await send_awards(base,i,joueur)
    group=app_commands.Group(name='distinction',description='Gestion des distinctions virtuelles par le staff',default_permissions=discord.Permissions(manage_guild=True))
    choices=[app_commands.Choice(name=f'{emoji} {name}',value=code) for code,(emoji,name,_) in data.MANUAL.items()]
    async def admin(i):
        if not await allowed(base,i): return False
        if not i.user.guild_permissions.manage_guild:
            await i18n.send(i,'Réservé à la gestion du serveur.',ephemeral=True); return False
        return True
    @group.command(name='attribuer',description='Attribuer une distinction virtuelle vérifiée')
    @app_commands.choices(recompense=choices)
    @app_commands.describe(motif='Motif vérifiable, visible uniquement par le bénéficiaire')
    async def attribuer(i:discord.Interaction,joueur:discord.Member,recompense:app_commands.Choice[str],motif:str):
        if not await admin(i): return
        if joueur.bot or joueur.guild.id!=base.GID:
            return await i18n.send(i,'Joueur invalide.',ephemeral=True)
        try: ok=data.grant(base.db,i.guild.id,joueur.id,recompense.value,i.user.id,motif)
        except ValueError as exc: return await i18n.send(i,str(exc),ephemeral=True)
        await i18n.send(i,'🏆 Distinction attribuée.' if ok else 'Cette distinction est déjà attribuée. Aucun changement.',ephemeral=True)
    @group.command(name='retirer',description='Retirer une distinction virtuelle du staff')
    @app_commands.choices(recompense=choices)
    async def retirer(i:discord.Interaction,joueur:discord.Member,recompense:app_commands.Choice[str]):
        if not await admin(i): return
        ok=data.revoke(base.db,i.guild.id,joueur.id,recompense.value)
        await i18n.send(i,'Distinction retirée.' if ok else 'Cette distinction n’était pas attribuée.',ephemeral=True)
    tree.add_command(group)
