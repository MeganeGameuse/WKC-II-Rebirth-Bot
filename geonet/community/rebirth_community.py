"""Read-only channel resolution, welcome and links; never changes guild configuration."""
import os
import logging
import discord
import geonet.localization.rebirth_i18n as i18n

log = logging.getLogger(__name__)


def resolve_channel(base, guild, key):
    env = 'REBIRTH_' + key.upper().replace('-', '_') + '_CHANNEL_ID'
    value = os.getenv(env)
    if value:
        try:
            return guild.get_channel(int(value))
        except ValueError:
            log.warning('ID de salon invalide : %s', env)
            return None
    if key == 'choisir-ses-roles':
        row = base.db.execute('SELECT channel_id FROM reaction_panel WHERE guild_id=?', (guild.id,)).fetchone()
        if row and guild.get_channel(row[0]):
            return guild.get_channel(row[0])
    names = {key, base.CHANNEL_NAMES.get(key, key)}
    if key == "ouvrir-un-ticket": names.add("🎫・ouvrir-un-ticket")
    matches = [ch for ch in guild.channels if ch.name in names]
    return matches[0] if len(matches) == 1 else None


def links(base, guild, member, items):
    view = discord.ui.View()
    for key, label in items:
        ch = resolve_channel(base, guild, key)
        if ch and ch.permissions_for(member).view_channel:
            view.add_item(discord.ui.Button(label=label, url=f'https://discord.com/channels/{guild.id}/{ch.id}'))
    return view if view.children else None


def welcome_embed(member):
    e = discord.Embed(title='⚜️ Bienvenue à Balandor !', colour=0xD4AF37,
        description=f'{member.mention}, tu viens de rejoindre **White Knight Chronicles II — Rebirth**, la communauté qui fait revivre GeoNet via Yuvi.\n\n'
        '**1. 📜 Règlement** — Lis et accepte les règles.\n'
        '**2. 🎭 Identité** — Choisis tes rôles par réaction.\n'
        '**3. 👤 Personnage** — Une fois validé, crée ta fiche avec `/profil`.\n'
        '**4. ⚔️ GeoNet** — Explore `/portail` et découvre les commandes via `/aide`.\n\n'
        'Pour recevoir le guide en MP, utilise `/guide`. Les nouveautés par MP sont facultatives (`/notifications`).')
    e.set_thumbnail(url=member.display_avatar.url)
    e.set_footer(text='⚜️ Rebirth • Une communauté, une passion, une aventure.')
    return e


async def welcome(base, member):
    if member.bot or member.guild.id != base.GID:
        return
    ch = resolve_channel(base, member.guild, 'bienvenue-welcome')
    if not isinstance(ch, discord.TextChannel):
        log.warning('Salon de bienvenue absent ou ambigu ; aucun salon créé.')
        return
    view = links(base, member.guild, member, [('reglement-rules','📜 Règlement'),('choisir-ses-roles','🎭 Mes rôles')])
    # URL-only buttons have no callbacks; language buttons are persistent.
    if view is None: view=discord.ui.View(timeout=None)
    view.timeout=None
    i18n.add_public_buttons(base,view,"welcome")
    kwargs={"view":view}
    try:
        await ch.send(content=member.mention, embed=welcome_embed(member),
                      allowed_mentions=discord.AllowedMentions(users=[member], roles=False, everyone=False), **kwargs)
    except discord.HTTPException:
        log.exception('Message public de bienvenue non envoyé')
