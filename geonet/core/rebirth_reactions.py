"""Recover existing reaction-panel references; never edit Discord configuration."""
import logging
import os
import re
import discord
import geonet.localization.rebirth_i18n as i18n

log = logging.getLogger(__name__)
PANELS = (
    ('reaction_panel', '[WKC V3 roles]', 'REACTIONS', 'REBIRTH_REACTION_PANEL_URL'),
    ('country_panel', '[WKC V2.2 countries]', 'COUNTRY_REACTIONS', 'REBIRTH_COUNTRY_PANEL_URL'),
)


def parse_link(value, guild_id):
    match = re.fullmatch(r'https://(?:discord\.com|discordapp\.com)/channels/(\d+)/(\d+)/(\d+)', value.strip())
    if not match or int(match[1]) != guild_id:
        raise ValueError('Lien de panneau invalide ou serveur différent.')
    return int(match[2]), int(match[3])


def valid_message(base, msg, mapping, marker=None):
    return (base.client.user is not None
            and msg.author.id == base.client.user.id
            and (marker is None or msg.content.strip() == marker)
            and set(mapping) <= {str(reaction.emoji) for reaction in msg.reactions})


async def fetch_panel(base, guild, ref, mapping, marker=None):
    channel = guild.get_channel(ref[0])
    if not isinstance(channel, discord.TextChannel):
        return None
    try:
        msg = await channel.fetch_message(ref[1])
    except discord.HTTPException:
        return None
    if valid_message(base, msg, mapping, marker):
        return channel.id, msg.id
    return None


async def locate(base, guild, row, mapping, marker, variable):
    value = os.getenv(variable)
    if value:
        ref = parse_link(value, guild.id)
        result = await fetch_panel(base, guild, ref, mapping, marker)
        if result is None:
            raise ValueError(f'{variable} : message, auteur, marqueur ou réactions non conformes.')
        return result
    # Preserve a valid reference even if the administrator renamed its channel.
    if row:
        result = await fetch_panel(base, guild, row, mapping, marker)
        if result is not None:
            return result
    if guild.id == DEFAULT_GUILD_ID:
        result = await fetch_panel(base, guild, DEFAULT_PANEL_REFS[variable], mapping, marker)
        if result is not None:
            return result
    channel_id = os.getenv('REBIRTH_CHOISIR_SES_ROLES_CHANNEL_ID')
    if channel_id:
        if not channel_id.isdecimal():
            raise ValueError('ID du salon de rôles invalide.')
        channel = guild.get_channel(int(channel_id))
    else:
        names = {'choisir-ses-roles', base.CHANNEL_NAMES['choisir-ses-roles']}
        matches = [ch for ch in guild.text_channels if ch.name in names]
        channel = matches[0] if len(matches) == 1 else None
    if not isinstance(channel, discord.TextChannel):
        raise ValueError('Salon des rôles absent ou ambigu. Configurer les liens exacts sur Railway.')
    matches = []
    async for msg in channel.history(limit=200):
        if valid_message(base, msg, mapping, marker):
            matches.append((channel.id, msg.id))
    if len(matches) != 1:
        raise ValueError(f'{marker} : {len(matches)} panneau(x) conforme(s) dans les 200 derniers messages. Configurer le lien exact.')
    return matches[0]


async def recover_panels(base):
    """Verify both existing messages, then atomically update only their SQLite refs."""
    guild = base.client.get_guild(base.GID)
    if guild is None or guild.me is None:
        raise RuntimeError('Serveur cible ou membre bot indisponible.')
    if not guild.me.guild_permissions.manage_roles or not base.client.intents.reactions:
        raise RuntimeError('Permissions de gestion des rôles ou intent réactions indisponibles.')
    pending = []
    for table, marker, mapping_name, variable in PANELS:
        mapping = getattr(base, mapping_name)
        if mapping != EXPECTED[mapping_name]:
            raise RuntimeError(f'Liste de rôles inattendue : {mapping_name}')
        for role_name in mapping.values():
            safe_role(base, guild, role_name)
        row = base.db.execute(f'SELECT channel_id,message_id FROM {table} WHERE guild_id=?', (guild.id,)).fetchone()
        found = await locate(base, guild, row, mapping, marker, variable)
        pending.append((table, row, found))
    if len({found for _, _, found in pending}) != len(PANELS):
        raise RuntimeError('Les deux panneaux doivent être distincts.')
    # No awaits during the transaction. Only the two panel references may change.
    with base.db:
        for table, old, found in pending:
            if old != found:
                base.db.execute(f'INSERT INTO {table}(guild_id,channel_id,message_id) VALUES(?,?,?) '
                                f'ON CONFLICT(guild_id) DO UPDATE SET channel_id=excluded.channel_id,message_id=excluded.message_id',
                                (guild.id, *found))
    for table, old, found in pending:
        log.info('Panneau %s : %s (salon=%s, message=%s)', table, 'OK' if old == found else 'RÉASSOCIÉ', *found)
    return sum(old != found for _, old, found in pending)

# Exact messages from the administrator's existing Discord. Environment overrides
# and valid saved references still take precedence; no new messages are created.
DEFAULT_GUILD_ID = 1580189456529494162
DEFAULT_PANEL_REFS = {
    'REBIRTH_REACTION_PANEL_URL': (1580334447541358623, 1580390642968830085),
    'REBIRTH_COUNTRY_PANEL_URL': (1580334447541358623, 1580390653819359295),
}
EXPECTED = {
    'REACTIONS': {'🎮': '🎮 Joueur PS3', '💻': '💻 Joueur RPCS3',
                  '⚔️': '⚔️ Notifications multi', '📢': '📢 Notifications Rebirth',
                  '🎥': '🎥 Notifications lives'},
    'COUNTRY_REACTIONS': {'🇫🇷': '🇫🇷 FR', '🇺🇸': '🇺🇸 US', '🇯🇵': '🇯🇵 JP'},
}


def approved_member(base, member):
    # Match the existing live reaction handler; do not bypass the rules gate.
    return not member.bot and (base.has_any(member, [base.MEMBER] + base.MOD + base.PROJECT + [base.ORDER[7]])
                               or member.guild_permissions.manage_guild)


def safe_role(base, guild, name):
    role = base.find_role(guild, name)
    if (role is None or role.managed or role.permissions.value
            or role >= guild.me.top_role or role.id == guild.id):
        raise RuntimeError(f'Rôle non conforme ou inaccessible : {name}')
    return role


async def sync_existing_roles(base):
    """Add missing cosmetic roles for existing reactions, never remove a role.

    Enumerate both validated messages completely before any role assignment.
    Live reaction events are serialized by the launcher during this operation.
    """
    from collections import defaultdict
    await recover_panels(base)
    guild = base.client.get_guild(base.GID)
    selections = defaultdict(set)
    for table, marker, mapping_name, _ in PANELS:
        mapping = getattr(base, mapping_name)
        row = base.db.execute(f'SELECT channel_id,message_id FROM {table} WHERE guild_id=?', (guild.id,)).fetchone()
        if not row:
            raise RuntimeError(f'Référence absente : {table}')
        channel = guild.get_channel(row[0])
        if not isinstance(channel, discord.TextChannel):
            raise RuntimeError(f'Salon non disponible : {table}')
        msg = await channel.fetch_message(row[1])
        if not valid_message(base, msg, mapping, marker):
            raise RuntimeError(f'Panneau non conforme : {table}')
        for reaction in msg.reactions:
            name = mapping.get(str(reaction.emoji))
            if name is None:
                continue
            async for user in reaction.users(limit=None):
                if not user.bot and user.id != base.client.user.id:
                    selections[user.id].add(name)
    # Validate all roles before making any assignments.
    for mapping in EXPECTED.values():
        for name in mapping.values():
            safe_role(base, guild, name)
    stats = {'members': len(selections), 'added': 0, 'present': 0,
             'unapproved': 0, 'absent': 0, 'errors': 0}
    for uid, names in sorted(selections.items()):
        try:
            member = await guild.fetch_member(uid)
        except discord.NotFound:
            stats['absent'] += 1
            continue
        except discord.HTTPException as exc:
            log.warning('Synchronisation : lecture membre impossible (%s)', type(exc).__name__)
            stats['errors'] += 1
            continue
        if not approved_member(base, member):
            stats['unapproved'] += 1
            continue
        held = {role.id for role in member.roles}
        for name in sorted(names):
            try:
                role = safe_role(base, guild, name)
                if role.id in held:
                    stats['present'] += 1
                    continue
                await member.add_roles(role, reason='Rebirth : rattrapage des réactions existantes', atomic=True)
                held.add(role.id)
                stats['added'] += 1
            except (discord.HTTPException, RuntimeError) as exc:
                stats['errors'] += 1
                log.warning('Synchronisation : attribution %s impossible (%s)', name, type(exc).__name__)
    log.info('Synchronisation des réactions : %s', stats)
    return stats


def install_sync_command(base, lock):
    from discord import app_commands
    @base.tree.command(name='sync_roles', description='Administration : réattribuer les rôles des réactions existantes')
    @app_commands.default_permissions(manage_guild=True)
    async def sync_roles(i: discord.Interaction):
        if (not i.guild or i.guild.id != base.GID or not
                (i.user.id == i.guild.owner_id or i.user.guild_permissions.administrator or
                 (i.user.guild_permissions.manage_guild and base.has_any(i.user, base.ADMIN)))):
            return await i18n.send(i,'Réservé au propriétaire et aux administrateurs autorisés.', ephemeral=True)
        await i.response.defer(ephemeral=True, thinking=True)
        try:
            async with lock:
                result = await sync_existing_roles(base)
        except Exception:
            log.exception('Synchronisation manuelle impossible')
            return await i18n.followup(i,'Synchronisation interrompue. Consulte les logs Railway. Aucun retrait de rôle effectué.', ephemeral=True)
        embed = discord.Embed(title='🎭 Synchronisation des rôles', colour=0xD4AF37,
                              description='Rattrapage des réactions existantes. Aucun rôle retiré.')
        for label, key in [('Membres analysés', 'members'), ('Rôles ajoutés', 'added'),
                           ('Rôles déjà présents', 'present'), ('Membres non validés', 'unapproved'),
                           ('Membres partis', 'absent'), ('Erreurs', 'errors')]:
            embed.add_field(name=label, value=str(result[key]), inline=True)
        await i18n.followup(i,embed=embed, ephemeral=True)
