"""Publication volontaire d'un tutoriel dans le forum Rebirth existant."""
import asyncio
import logging
import unicodedata
import discord
import geonet.localization.rebirth_i18n as i18n
from discord import app_commands
from geonet.tutorials.rebirth_tutoriels_traductions import TRANSLATIONS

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


TITLE_2 = '🎮 [TUTO 02] — Installer White Knight Chronicles II dans RPCS3'
DESCRIPTION_2 = r'''Bienvenue, aventurier ! Après le TUTO 01, installe la version américaine de White Knight Chronicles II dans RPCS3 pour rejoindre Rebirth.

**1️⃣ Choisir la bonne édition**
• 🇺🇸 **`BLUS30784` : version américaine à installer pour le moment.**
• 🇯🇵 `BCJS30042` : base japonaise de référence pour les futurs travaux Rebirth (traduction et contenus 1.15). Ne l’installe pas à la place de la BLUS pour suivre ce tutoriel.
• 🇪🇺 `BCES01085` : édition européenne, non retenue pour cette installation.
La référence technique japonaise et la version actuellement demandée aux joueurs sont donc distinctes. Attends les consignes officielles Rebirth avant toute migration.

**2️⃣ Préparer ta copie personnelle**
Utilise une copie de ton propre disque obtenue légalement, dans un format reconnu par RPCS3. Le [guide RPCS3](https://rpcs3.net/quickstart) explique la préparation des jeux. Aucun lien de téléchargement de jeu n’est fourni.
Conserve ta copie originale intacte et place les fichiers de travail sur un SSD si possible, par exemple `D:\JeuxPS3`.

**3️⃣ Ajouter le jeu à RPCS3**
📁 **Format dossier :** le dossier du jeu doit contenir `PS3_GAME` (avec `PARAM.SFO` et `USRDIR`) et normalement `PS3_DISC.SFB`. Dans RPCS3, utilise **File → Add Games**, sélectionne le dossier du jeu ou son dossier parent, puis vérifie son apparition dans la liste.
💿 **Format ISO :** les versions récentes de RPCS3 prennent en charge les ISO déchiffrées compatibles. Utilise **File → Add ISO Games** (le libellé peut varier) et sélectionne l’image ou son dossier selon la fenêtre. Si l’option manque, vérifie ta version de RPCS3 ou utilise une copie au format dossier compatible.
Ne place pas une copie disque dans `dev_hdd0/game` et ne renomme pas simplement une ISO en dossier.

**4️⃣ Vérifier la version**
Dans la liste des jeux, repère le titre, le numéro de série et la colonne Version. Vérifie impérativement que le numéro de série est `BLUS30784`. Si ce n’est pas le cas, arrête-toi et vérifie ton édition. Ne mélange pas les fichiers de différentes régions.

**5️⃣ Premier lancement**
Double-clique sur le jeu. Laisse RPCS3 compiler les modules et shaders, puis laisse le jeu effectuer son éventuelle installation de données. Vérifie que le menu apparaît. Si tu as déjà des sauvegardes, conserve une copie avant tout changement. Ne supprime pas tes données pour résoudre une erreur.

**🛠️ En cas de problème**
Jeu absent : vérifie la structure du dossier ou le format de l’image, et rafraîchis la liste. Écran noir ou erreur : communique le numéro de série, la version de RPCS3, ton matériel et le message d’erreur dans ce sujet (sans données personnelles).

**➡️ Prochaine étape : suivre les consignes Rebirth pour BLUS30784**
N’installe pas la mise à jour JAP 1.15 sur la BLUS30784, ni un patch d’une autre région. Les mises à jour compatibles, GeoNet, RPCN et les réglages seront traités séparément.

📖 [Guide de démarrage](https://rpcs3.net/quickstart) • [Compatibilité](https://rpcs3.net/compatibility) • [Versions RPCS3](https://github.com/RPCS3/rpcs3/releases)'''
TUTORIALS = {1: (TITLE, DESCRIPTION), 2: (TITLE_2, DESCRIPTION_2)}


def same_title(name, number=1):
    # Le numéro stable empêche aussi un doublon si le titre a été légèrement modifié.
    normalized = unicodedata.normalize('NFKC', name).casefold()
    return f'[tuto {number:02d}]' in normalized or normalized == TUTORIALS[number][0].casefold()


def authorized(i):
    return (i.guild is not None and i.guild.id == GUILD_ID and
            (i.user.id == i.guild.owner_id or i.user.guild_permissions.administrator))


async def find_existing(guild, forum, number=1):
    for thread in await guild.active_threads():
        if thread.parent_id == forum.id and same_title(thread.name, number):
            return thread
    async for thread in forum.archived_threads(limit=None):
        if same_title(thread.name, number):
            return thread
    return None


def tutorial_embed(number, lang='FR'):
    title, description = (f'⚜️ ARCHIVES ROYALES — TUTORIEL {number:02d}', TUTORIALS[number][1]) if lang=='FR' else TRANSLATIONS[number,lang]
    embed = discord.Embed(title=title, description=description, colour=0xD4AF37)
    footer={'FR':'Guide communautaire','US':'Community guide','JP':'コミュニティガイド'}[lang]
    embed.set_footer(text=f'White Knight Chronicles II — Rebirth • {footer}')
    return embed


async def update_existing(thread, bot_id, number=2, view=None):
    # Un post de forum possède un message initial dont l’identifiant est celui du fil.
    if thread.archived or thread.locked:
        raise ValueError('Le sujet est archivé ou verrouillé. Réouvre-le manuellement avant de relancer l’actualisation.')
    message = await thread.fetch_message(thread.id)
    expected = f'⚜️ ARCHIVES ROYALES — TUTORIEL {number:02d}'
    if message.author.id != bot_id or len(message.embeds) != 1 or message.embeds[0].title != expected:
        raise ValueError('Le message initial ne correspond pas au tutoriel publié par ce bot. Aucune modification effectuée.')
    kwargs={'view':view} if view is not None else {}
    if view is not None:
        ids=[getattr(c,'custom_id',None) for row in message.components for c in row.children]
        allowed={c.custom_id for c in view.children}
        if ids and (len(ids)!=len(allowed) or set(ids)!=allowed):
            raise ValueError('Le sujet possède déjà d’autres boutons. Aucune modification effectuée.')
    await message.edit(embed=tutorial_embed(number), allowed_mentions=discord.AllowedMentions.none(), **kwargs)


async def publish(guild, forum, number=1, view=None):
    title, description = TUTORIALS[number]
    existing = await find_existing(guild, forum, number)
    if existing is not None:
        return existing, False
    kwargs = {'view':view} if view is not None else {}
    if forum.flags.require_tag:
        tags = [tag for tag in forum.available_tags if tag.name.strip().casefold() in ('tuto', 'tutoriel', 'guide') and not tag.moderated]
        if len(tags) != 1:
            raise ValueError('Le forum exige une étiquette. Aucune étiquette Tuto/Tutoriel/Guide non modérée et unique n’a été trouvée. Vérifie les étiquettes du forum.')
        kwargs['applied_tags'] = tags
    embed = tutorial_embed(number)
    result = await forum.create_thread(name=title, embed=embed, allowed_mentions=discord.AllowedMentions.none(), **kwargs)
    return result.thread, True


def install(base):
    from geonet.localization.rebirth_langues import make_view, install_posts
    install_posts(base)
    views = {}
    for number in TUTORIALS:
        def render(i,lang,number=number):
            # Boutons des seuls sujets et messages initiaux du forum de référence.
            if (getattr(i.channel,'parent_id',None)!=FORUM_ID or i.message.id!=i.channel.id
                    or not same_title(i.channel.name,number) or len(i.message.embeds)!=1
                    or i.message.embeds[0].title!=f'⚜️ ARCHIVES ROYALES — TUTORIEL {number:02d}'):
                return None
            return {'embed':tutorial_embed(number,lang)}
        views[number]=make_view(base,f'tuto{number}',render)
        base.client.add_view(views[number])
    lock = asyncio.Lock()

    async def run_publication(i, number, actualiser=False):
        if not authorized(i) or base.GID != GUILD_ID:
            return await i18n.send(i,'Commande réservée aux administrateurs du serveur Rebirth.', ephemeral=True)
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
                thread, created = await publish(i.guild, forum, number, views[number])
                if actualiser and not created:
                    await update_existing(thread, me.id, number, views[number])
                    text = '✅ Tutoriel actualisé sur le sujet existant'
                else:
                    text = '✅ Tutoriel publié' if created else 'ℹ️ Tutoriel déjà présent, aucun doublon créé'
                await i18n.followup(i,f'{text} : {thread.jump_url}', ephemeral=True, allowed_mentions=discord.AllowedMentions.none())
            except ValueError as exc:
                await i18n.followup(i,str(exc), ephemeral=True)
            except discord.HTTPException:
                logging.exception('Publication du tutoriel %02d : échec Discord', number)
                await i18n.followup(i,'Discord a refusé la publication ou la vérification des sujets. Aucun nouvel essai automatique. Vérifie les permissions et relance la commande.', ephemeral=True)

    @base.tree.command(name='publier_tuto_rpcs3', description='Admin : publier le tutoriel RPCS3 dans les Archives royales')
    @app_commands.default_permissions(administrator=True)
    async def publier_tuto_rpcs3(i: discord.Interaction, actualiser: bool = False):
        await run_publication(i, 1, actualiser)

    @base.tree.command(name='publier_tuto_wkc2', description='Admin : publier le tutoriel 02 d’installation de WKC II')
    @app_commands.default_permissions(administrator=True)
    async def publier_tuto_wkc2(i: discord.Interaction, actualiser: bool = False):
        await run_publication(i, 2, actualiser)
