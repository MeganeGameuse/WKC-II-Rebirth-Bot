"""Publication volontaire d'un tutoriel dans le forum Rebirth existant."""
import asyncio
import logging
import unicodedata
import discord
from discord import app_commands

GUILD_ID = 1580189456529494162
FORUM_ID = 1580334504298680575
TITLE = '💻 [TUTO 01] — Installer RPCS3 et le firmware PS3'
DESCRIPTION = '''Bienvenue, aventurier ! Ce guide Windows te prépare à rejoindre la communauté White Knight Chronicles II — Rebirth.

**Prérequis**
Un PC compatible, des pilotes graphiques à jour et de l’espace disque pour l’émulateur et les jeux. Consulte les exigences dans le guide RPCS3.

**1️⃣ Télécharger RPCS3**
• [Téléchargement officiel](https://rpcs3.net/download)
• Choisis la version Windows adaptée à ton PC.
• Extrais entièrement l’archive avec [7-Zip](https://www.7-zip.org/) dans un dossier dédié, par exemple `C:\\RPCS3`.
• Si nécessaire, installe le [redistribuable Microsoft Visual C++ x64](https://aka.ms/vs/17/release/VC_redist.x64.exe).
• Lance `rpcs3.exe` depuis le dossier extrait.

**2️⃣ Télécharger le firmware PS3**
• Ouvre la [page officielle PlayStation](https://www.playstation.com/fr-fr/support/hardware/ps3/system-software/).
• Dans la partie « Mise à jour par ordinateur », télécharge la dernière version officielle. Au besoin, fais un clic droit sur le lien puis « Enregistrer sous ».
• Le fichier attendu est `PS3UPDAT.PUP`. Ne le décompresse pas.

**3️⃣ Installer le firmware dans RPCS3**
• Dans RPCS3, ouvre **File → Install Firmware**.
• Sélectionne `PS3UPDAT.PUP` et confirme si nécessaire.
• Attends la fin de l’installation et de la compilation des modules. Ne ferme pas RPCS3 pendant cette opération.

**4️⃣ Vérifier l’installation**
• Vérifie que l’installation se termine sans erreur.
• RPCS3 est maintenant prêt pour l’étape d’installation de ton jeu, sous réserve de sa compatibilité.
• Le firmware PS3 et la mise à jour JAP 1.15 du jeu sont deux éléments distincts.

**🛠️ Besoin d’aide ?**
Réponds à ce sujet avec ton système, processeur, carte graphique, RAM, version RPCS3 et une capture de l’erreur (sans données personnelles).

📖 [Guide de démarrage RPCS3](https://rpcs3.net/quickstart)
⚠️ Utilise les téléchargements officiels et une copie du jeu obtenue légalement.'''


def same_title(name):
    # Le numéro stable empêche aussi un doublon si le titre a été légèrement modifié.
    normalized = unicodedata.normalize('NFKC', name).casefold()
    return '[tuto 01]' in normalized or normalized == TITLE.casefold()


def authorized(i):
    return (i.guild is not None and i.guild.id == GUILD_ID and
            (i.user.id == i.guild.owner_id or i.user.guild_permissions.administrator))


async def find_existing(guild, forum):
    for thread in await guild.active_threads():
        if thread.parent_id == forum.id and same_title(thread.name):
            return thread
    async for thread in forum.archived_threads(limit=None):
        if same_title(thread.name):
            return thread
    return None


async def publish(guild, forum):
    existing = await find_existing(guild, forum)
    if existing is not None:
        return existing, False
    kwargs = {}
    if forum.flags.require_tag:
        tags = [tag for tag in forum.available_tags if tag.name.strip().casefold() in ('tuto', 'tutoriel', 'guide') and not tag.moderated]
        if len(tags) != 1:
            raise ValueError('Le forum exige une étiquette. Aucune étiquette Tuto/Tutoriel/Guide non modérée et unique n’a été trouvée. Vérifie les étiquettes du forum.')
        kwargs['applied_tags'] = tags
    embed = discord.Embed(title='⚜️ ARCHIVES ROYALES — TUTORIEL 01', description=DESCRIPTION, colour=0xD4AF37)
    embed.set_footer(text='White Knight Chronicles II — Rebirth • Guide communautaire')
    result = await forum.create_thread(name=TITLE, embed=embed, allowed_mentions=discord.AllowedMentions.none(), **kwargs)
    return result.thread, True


def install(base):
    lock = asyncio.Lock()

    @base.tree.command(name='publier_tuto_rpcs3', description='Admin : publier le tutoriel RPCS3 dans les Archives royales')
    @app_commands.default_permissions(administrator=True)
    async def publier_tuto_rpcs3(i: discord.Interaction):
        if not authorized(i) or base.GID != GUILD_ID:
            return await i.response.send_message('Commande réservée aux administrateurs du serveur Rebirth.', ephemeral=True)
        await i.response.defer(ephemeral=True)
        async with lock:
            try:
                forum = await i.guild.fetch_channel(FORUM_ID)
                if not isinstance(forum, discord.ForumChannel) or forum.guild.id != GUILD_ID:
                    raise ValueError('Le salon cible n’est pas le forum Rebirth attendu.')
                me = i.guild.me
                if me is None:
                    raise ValueError('Le bot ne peut pas vérifier ses permissions.')
                p = forum.permissions_for(me)
                if not (p.view_channel and p.send_messages and p.read_message_history and p.embed_links):
                    raise ValueError('Le bot doit pouvoir voir le forum, y créer un post, lire l’historique et intégrer des liens.')
                thread, created = await publish(i.guild, forum)
                text = '✅ Tutoriel publié' if created else 'ℹ️ Tutoriel déjà présent, aucun doublon créé'
                await i.followup.send(f'{text} : {thread.jump_url}', ephemeral=True, allowed_mentions=discord.AllowedMentions.none())
            except ValueError as exc:
                await i.followup.send(str(exc), ephemeral=True)
            except discord.HTTPException:
                logging.exception('Publication du tutoriel RPCS3 : échec Discord')
                await i.followup.send('Discord a refusé la publication ou la vérification des sujets. Aucun nouvel essai automatique. Vérifie les permissions et relance la commande.', ephemeral=True)
