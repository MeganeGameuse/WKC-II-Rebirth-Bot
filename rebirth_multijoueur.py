"""Dynamic community board: no role, channel or permission configuration changes."""
import asyncio
import logging
import time

import discord
from discord import app_commands
from rebirth_community import resolve_channel
import rebirth_multijoueur_data as data

log = logging.getLogger(__name__)
FOOTER = '⚜️ REBIRTH • Centre multijoueur GeoNet'
MODES = {'play': ('🟢', 'Disponibles pour jouer'),
         'help': ('🤝', 'Proposent leur aide'), 'need': ('🆘', 'Recherchent de l’aide')}
NONE = discord.AllowedMentions.none()


def destination(base, guild):
    if guild is None or guild.id != base.GID:
        return None
    ch = resolve_channel(base, guild, 'sessions-coop')
    return ch if isinstance(ch, discord.TextChannel) else None


def can_read(channel, member):
    if channel is None or member is None:
        return False
    p = channel.permissions_for(member)
    return p.view_channel and p.read_message_history


def approved(base, member):
    return (member is not None and not member.bot and
            (member.guild_permissions.manage_guild or base.has_any(member, [base.MEMBER] + base.MOD + base.PROJECT + [base.ORDER[7]])))


def clean(value, size):
    return discord.utils.escape_markdown(str(value or '').replace('\n', ' ').replace('\r', ' '))[:size]


def render(base, guild, channel, now=None):
    now = int(time.time()) if now is None else now
    e = discord.Embed(title='⚔️ Centre multijoueur GeoNet', colour=0x203C61,
                      description='**Le rassemblement des aventuriers de Balandor**\n'
                      'Disponibilités déclarées sur Discord, et non connexions réelles au jeu.\n'
                      'Choisis un statut public pour 2 heures, ou retire-le à tout moment.')
    groups = {mode: [] for mode in MODES}
    for uid, mode, until in data.presence(base.db, guild.id, channel.id, now):
        member = guild.get_member(uid)
        if mode in groups and approved(base, member) and can_read(channel, member):
            groups[mode].append((uid, until))
    for mode, (emoji, name) in MODES.items():
        rows = groups[mode]
        text = '\n'.join(f'<@{uid}> · jusqu’à <t:{until}:t>' for uid, until in rows[:8])
        if len(rows) > 8:
            text += f'\n… et {len(rows)-8} autre(s).'
        e.add_field(name=f'{emoji} {name} ({len(rows)})', value=text or 'Aucun aventurier pour le moment.', inline=False)
    rows = data.expeditions(base.db, channel.id, now)
    if not rows:
        e.add_field(name='📜 Expéditions ouvertes', value='Aucune expédition publiée. Utilise `/groupe` dans ce salon.', inline=False)
    for sid, activity, platform, capacity, count, starts, gr, version, mid in rows:
        state = '🟠 Complet' if count >= capacity else '🟢 Places disponibles'
        time_label = (f'<t:{starts}:F> · <t:{starts}:R>' if starts else 'Horaire non structuré')
        e.add_field(name=f'⚔️ #{sid} — {clean(activity, 120)}',
                    value=f'**{clean(platform, 20)}** · GR {gr}+ · **{count}/{capacity}** · {state}\n'
                          f'{time_label}\nVersion : {clean(version, 60) or "Toutes"}\n'
                          f'[Ouvrir l’annonce](https://discord.com/channels/{guild.id}/{channel.id}/{mid})', inline=False)
    if rows:
        e.description += '\nJusqu’à 8 expéditions ouvertes affichées ; `/sessions` pour les autres annonces.'
    e.set_footer(text=FOOTER)
    return e


async def send_center(base, interaction):
    """Portal and /multijoueur use the same presentation and access checks."""
    channel = destination(base, interaction.guild)
    if not can_read(channel, interaction.user):
        return await interaction.response.send_message('Le salon des expéditions n’est pas accessible. Contacte le staff.', ephemeral=True)
    await interaction.response.send_message(embed=render(base, interaction.guild, channel),
        view=base.rebirth_center_view(), ephemeral=True, allowed_mentions=NONE)


def install(base):
    db, client, tree = base.db, base.client, base.tree
    data.migrate(db)
    lock = asyncio.Lock()

    def owned_message(msg):
        return (client.user is not None and msg.author.id == client.user.id and
                any(e.footer.text == FOOTER for e in msg.embeds))

    async def lookup(guild, channel):
        ref = data.board_ref(db, guild.id)
        if not ref:
            return None
        if ref[0] != channel.id:
            raise RuntimeError('Le salon des sessions a changé : aucun déplacement automatique du tableau.')
        try:
            msg = await channel.fetch_message(ref[1])
        except discord.NotFound:
            return None
        if not owned_message(msg):
            raise RuntimeError('La référence du tableau ne désigne plus un message Rebirth valide.')
        return msg

    async def refresh(guild):
        channel = destination(base, guild)
        if channel is None or not data.board_ref(db, guild.id):
            return
        async with lock:
            msg = await lookup(guild, channel)
            if msg is None:
                return  # Staff can explicitly republish; no message is created by the worker.
            embed = render(base, guild, channel)
            old = next(e for e in msg.embeds if e.footer.text == FOOTER)
            # Ignore Discord's server-side embed metadata, compare only content we own.
            def signature(e):
                return (e.title, e.description, e.colour.value if e.colour else None,
                        tuple((f.name, f.value, f.inline) for f in e.fields), e.footer.text)
            if signature(old) != signature(embed) or not msg.components:
                await msg.edit(embed=embed, view=CenterView(), allowed_mentions=NONE)

    async def refresh_safely(guild):
        try:
            await refresh(guild)
        except Exception:
            log.exception('Centre multijoueur : tableau non actualisé ; aucune configuration modifiée.')

    class CenterView(discord.ui.View):
        def __init__(self):
            super().__init__(timeout=None)

        async def interaction_check(self, i):
            if not await tree.interaction_check(i):
                return False
            ch = destination(base, i.guild)
            if not can_read(ch, i.user):
                await i.response.send_message('Le salon des expéditions n’est pas accessible.', ephemeral=True)
                return False
            return True

        async def choose(self, i, mode):
            ch = destination(base, i.guild)
            data.set_presence(db, i.guild.id, ch.id, i.user.id, mode, int(time.time()))
            if mode:
                text = 'Ton statut est public dans le Centre multijoueur pendant 2 heures. Tu peux le retirer à tout moment.'
            else:
                text = 'Ton statut public a été retiré.'
            if i.message and i.message.flags.ephemeral:
                await i.response.edit_message(embed=render(base, i.guild, ch), view=CenterView(), allowed_mentions=NONE)
                await i.followup.send(text, ephemeral=True)
            else:
                await i.response.send_message(text, ephemeral=True)
            await refresh_safely(i.guild)

        @discord.ui.button(label='Disponible 2 h', emoji='🟢', style=discord.ButtonStyle.success, custom_id='wkc:multi:play')
        async def play(self, i, button):
            await self.choose(i, 'play')

        @discord.ui.button(label='Proposer mon aide', emoji='🤝', custom_id='wkc:multi:help')
        async def help(self, i, button):
            await self.choose(i, 'help')

        @discord.ui.button(label='Chercher de l’aide', emoji='🆘', custom_id='wkc:multi:need')
        async def need(self, i, button):
            await self.choose(i, 'need')

        @discord.ui.button(label='Retirer mon statut', emoji='⚪', custom_id='wkc:multi:off')
        async def off(self, i, button):
            await self.choose(i, None)

        @discord.ui.button(label='Organiser une expédition', emoji='⚔️', style=discord.ButtonStyle.primary, row=1, custom_id='wkc:multi:create')
        async def create(self, i, button):
            ch = destination(base, i.guild)
            text = (f'Va dans {ch.mention} et utilise `/groupe` : plateforme, activité, horaire, places et GR minimum.\n'
                    'Le bot publiera l’annonce interactive avec ses boutons d’inscription.\n'
                    'Crée ton profil avec `/profil` si nécessaire ; vérifie ton fuseau horaire dans `/moi`.')
            await i.response.send_message(text, ephemeral=True, allowed_mentions=NONE)

        @discord.ui.button(label='Actualiser', emoji='🔄', row=1, custom_id='wkc:multi:refresh')
        async def reload(self, i, button):
            ch = destination(base, i.guild)
            # For the public board update through the same locked path. For a
            # personal preview update just that private response.
            ref = data.board_ref(db, i.guild.id)
            if ref and i.message and i.message.id == ref[1] and i.channel_id == ref[0]:
                await i.response.defer(ephemeral=True, thinking=True)
                await refresh_safely(i.guild)
                await i.followup.send('Actualisation demandée.', ephemeral=True)
            else:
                await i.response.edit_message(embed=render(base, i.guild, ch), view=CenterView(), allowed_mentions=NONE)

    base.rebirth_center_view = CenterView
    client.add_view(CenterView())

    @tree.command(name='multijoueur', description='Ouvrir le centre des disponibilités, de l’entraide et des expéditions')
    async def multijoueur(i: discord.Interaction):
        await send_center(base, i)

    @tree.command(name='publier_multijoueur', description='Staff : publier ou actualiser le tableau permanent des sessions')
    @app_commands.default_permissions(manage_guild=True)
    async def publier(i: discord.Interaction):
        ch = destination(base, i.guild)
        if not i.user.guild_permissions.manage_guild or not can_read(ch, i.user) or i.channel_id != ch.id:
            return await i.response.send_message('Réservé au staff, dans le salon des sessions configuré.', ephemeral=True)
        if not ch.permissions_for(i.user).send_messages:
            return await i.response.send_message('Tu ne peux pas publier dans ce salon.', ephemeral=True)
        bot_perms = ch.permissions_for(i.guild.me)
        if not (bot_perms.view_channel and bot_perms.read_message_history and bot_perms.send_messages and bot_perms.embed_links):
            return await i.response.send_message('Le bot ne dispose pas des accès nécessaires. Aucun droit modifié.', ephemeral=True)
        await i.response.defer(ephemeral=True, thinking=True)
        try:
            async with lock:
                msg = await lookup(i.guild, ch)
                embed = render(base, i.guild, ch)
                if msg is None:
                    msg = await ch.send(embed=embed, view=CenterView(), allowed_mentions=NONE)
                    data.save_board(db, i.guild.id, ch.id, msg.id)
                else:
                    await msg.edit(embed=embed, view=CenterView(), allowed_mentions=NONE)
            await i.followup.send(f'Tableau disponible : {msg.jump_url}\nTu peux l’épingler manuellement.', ephemeral=True, allowed_mentions=NONE)
        except Exception:
            log.exception('Publication du Centre multijoueur impossible')
            await i.followup.send('Publication impossible. Consulte les logs Railway ; aucune permission n’a été modifiée.', ephemeral=True)

    async def worker():
        while not client.is_closed():
            try:
                data.prune(db, int(time.time()))
                guild = client.get_guild(base.GID)
                if guild is not None:
                    await refresh_safely(guild)
            except Exception:
                log.exception('Centre multijoueur : contrôle périodique impossible')
            await asyncio.sleep(60)

    return worker
