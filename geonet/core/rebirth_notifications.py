"""Opt-in help and deployment notices; no changes to Discord roles or channels."""
import asyncio
import hashlib
import json
from datetime import datetime, timezone

import discord
import geonet.localization.rebirth_i18n as i18n
from discord import app_commands

# Public commands explicitly documented here are eligible for release notices.
# Future additions: register the slash command AND add its usage to this catalogue.
CATALOG = {
    'salons': 'Explore les catégories et les salons accessibles, avec leurs guides et commandes.',
    'portail': 'Ouvre le menu interactif GeoNet depuis un salon accessible.',
    'aide': 'Affiche ce guide en privé dans Discord, sans envoyer de MP.',
    'profil': 'Crée ou consulte une fiche RPG. Les fiches privées restent masquées.',
    'moi': 'Ouvre ton espace personnel : informations avancées, préférences et sessions.',
    'avatar': 'Ajoute une capture de ton personnage (PNG, JPG, WebP, 2 Mo) ou retire-la.',
    'joueurs': 'Filtre les profils par plateforme, région et GR.',
    'disponible': 'Renseigne ton horaire et ton statut d’entraide.',
    'groupe': 'Dans le salon des sessions, crée une expédition : maintenant, 21h30, demain 21:30 ou date complète. Confirme avant publication.',
    'multijoueur': 'Ouvre le centre : disponibilités pour 2 h, entraide et formulaire Organiser une expédition.',
    'build': 'Ouvre la bibliothèque, crée et publie tes builds ou recherche par arme, rôle ou version.',
    'distinctions': 'Consulte tes récompenses virtuelles et leur progression, sans nouveau rôle Discord.',
    'favoris': 'Retrouve tes builds favoris ; les builds privés des autres ne sont pas visibles.',
    'sessions': 'Affiche les dernières expéditions ouvertes et leurs numéros.',
    'rejoindre': 'Inscris-toi à une session par son numéro (ou utilise le bouton de son annonce).',
    'quitter': 'Quitte une session par son numéro ou son bouton.',
    'fermer': 'Organisateur ou staff : ferme une session par son numéro ou son bouton.',
    'roles': 'Retrouve le panneau de réactions pour choisir tes rôles.',
    'roadmap': 'Consulte les statuts du projet Rebirth renseignés par l’équipe.',
    'geonet': 'Consulte les informations générales sur GeoNet.',
    'suggestion': 'Propose une idée dans le forum prévu à cet effet.',
    'bug': 'Signale un bug avec plateforme, version et reproduction, sans données privées.',
    'supprimer_profil': 'Supprime ton profil joueur de l’annuaire.',
    'guide': 'Demande un exemplaire de ce guide en message privé, sans abonnement automatique.',
    'notifications': 'Active ou désactive les MP de nouveautés ; consulte aussi ton état d’abonnement.',
    'encyclopedie': 'Recherche monstres (avec image 3D), zones, objets, armes et équipements du jeu en FR, EN ou JP.',
    'photo_monstre': 'Propose une photo de monstre, même déjà illustré, à faire valider par le propriétaire.',
    'monstre': 'Consulte les butins référencés et les PV de base par niveau.',
    'objet': 'Recherche un objet et ses sources référencées.',
    'materiau': 'Retrouve les monstres associés à un matériau, sans taux de drop supposé.',
    'soutenir': 'Consulte le soutien facultatif et le compteur mensuel Rebirth.',
    'donation': 'Accède au lien PayPal et aux instructions de participation.',
    'financement': 'Consulte les participations nettes du mois.',
    'mes_dons': 'Consulte tes participations privées et choisis leur visibilité.',
    'bilan_financier': 'Consulte les bilans mensuels des participations.',
    'nouveautes': 'Consulte les changements récents, même sans abonnement MP.',
}
RELEASE_NOTES = 'L’Encyclopédie royale s’agrandit : les monstres du jeu avec leurs zones, niveaux, PV et butins référencés, plus des centaines d’armes et plus de 4 600 objets (armures, accessoires, consommables, matériaux…) avec statistiques et recettes. Les premiers monstres (plaines de Balastor) ont maintenant leur image 3D, avec un bouton Agrandir et un affichage mobile ou PC. Tape un nom dans /encyclopedie ou utilise les boutons Monstres, Zone, Armes et Objets du jeu. Éléments et effets restent en anglais ; taux de butin et lieux d’obtention hors monstres ne sont pas encore confirmés.'


def migrate(db):
    with db:
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_dm_preferences (
            guild_id INTEGER NOT NULL, uid INTEGER NOT NULL,
            enabled INTEGER NOT NULL DEFAULT 0, known TEXT,
            PRIMARY KEY(guild_id,uid))''')
        db.execute('''CREATE TABLE IF NOT EXISTS rebirth_dm_deliveries (
            guild_id INTEGER NOT NULL, uid INTEGER NOT NULL, fingerprint TEXT NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL,
            PRIMARY KEY(guild_id,uid,fingerprint))''')


def catalogue(base):
    return {name: usage for name, usage in CATALOG.items() if base.tree.get_command(name) is not None}


def fingerprint(commands):
    return hashlib.sha256(json.dumps(commands,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def current(db,gid,uid):
    row=db.execute('SELECT enabled,known FROM rebirth_dm_preferences WHERE guild_id=? AND uid=?',(gid,uid)).fetchone()
    return (bool(row[0]),json.loads(row[1]) if row[1] else None) if row else (False,None)


def set_enabled(db,gid,uid,enabled):
    with db:
        db.execute('''INSERT INTO rebirth_dm_preferences(guild_id,uid,enabled) VALUES(?,?,?)
            ON CONFLICT(guild_id,uid) DO UPDATE SET enabled=excluded.enabled''',(gid,uid,int(enabled)))


def remember(db,gid,uid,commands):
    with db:
        db.execute('''INSERT INTO rebirth_dm_preferences(guild_id,uid,known) VALUES(?,?,?)
            ON CONFLICT(guild_id,uid) DO UPDATE SET known=excluded.known''',
            (gid,uid,json.dumps(commands,ensure_ascii=False,sort_keys=True)))


def claim(db,gid,uid,key):
    # Claim before an external send; on ambiguous interruption never auto-send twice.
    with db:
        result=db.execute('INSERT OR IGNORE INTO rebirth_dm_deliveries VALUES(?,?,?,?,?)',
            (gid,uid,key,'pending',datetime.now(timezone.utc).isoformat()))
        return result.rowcount==1


def finish(db,gid,uid,key,status,commands=None):
    with db:
        db.execute('UPDATE rebirth_dm_deliveries SET status=? WHERE guild_id=? AND uid=? AND fingerprint=?',
            (status,gid,uid,key))
        if commands is not None:
            db.execute('UPDATE rebirth_dm_preferences SET known=? WHERE guild_id=? AND uid=?',
                (json.dumps(commands,ensure_ascii=False,sort_keys=True),gid,uid))


def channel_link(base, member, key):
    g=getattr(member,'guild',None)
    if not g: return None
    if key=='choisir-ses-roles':
        row=base.db.execute('SELECT channel_id FROM reaction_panel WHERE guild_id=?',(g.id,)).fetchone()
        ch=g.get_channel(row[0]) if row else None
        if ch and ch.permissions_for(member).view_channel: return f'[{ch.name}](https://discord.com/channels/{g.id}/{ch.id})'
    ch=discord.utils.get(g.channels,name=base.CHANNEL_NAMES.get(key,key))
    if ch and ch.permissions_for(member).view_channel: return f'[{ch.name}](https://discord.com/channels/{g.id}/{ch.id})'
    return None


def guide_embed(base,member):
    cmds=catalogue(base)
    e=discord.Embed(title='📖 Le grimoire de GeoNet',colour=0x203C61,
        description='Bienvenue à Balandor ! Les commandes ci-dessous s’utilisent **dans un salon de ton serveur Discord**, pas dans ce MP. Tape `/`, choisis Le Gardien de GeoNet puis la commande. Accepte le règlement au préalable. Les réponses privées ne sont visibles que par toi.')
    groups=[('👤 Personnage et navigation',('portail','salons','aide','profil','moi','avatar','joueurs','disponible','supprimer_profil')),
            ('⚔️ Expéditions GeoNet',('multijoueur','groupe','sessions','rejoindre','quitter','fermer')),
            ('🗡️ Bibliothèque de builds',('build','favoris','distinctions')),
            ('📖 Encyclopédie royale',('encyclopedie','monstre','objet','materiau','photo_monstre')),
            ('🏰 Communauté et projet',('roles','roadmap','geonet','suggestion','bug')),
            ('💎 Soutien Rebirth',('soutenir','donation','financement','mes_dons','bilan_financier')),
            ('✉️ Guide et notifications',('guide','notifications','nouveautes'))]
    seen=set()
    for title,names in groups:
        lines=[f'**/{n}** — {cmds[n]}' for n in names if n in cmds]
        if lines: e.add_field(name=title,value='\n'.join(lines),inline=False)
        seen.update(names)
    extra=[f'**/{n}** — {v}' for n,v in cmds.items() if n not in seen]
    if extra: e.add_field(name='Autres commandes',value='\n'.join(extra)[:1024],inline=False)
    links=[channel_link(base,member,key) for key in ('reglement-rules','choisir-ses-roles','general-fr','sessions-coop')]
    links=[v for v in links if v]
    if links: e.add_field(name='🧭 Salons utiles',value='\n'.join(links),inline=False)
    e.set_footer(text='⚜️ Rebirth • MP facultatifs : /notifications')
    return e


def updates_embed(before,after):
    added=[f'**/{n}** — {v}' for n,v in after.items() if n not in before]
    changed=[f'**/{n}** — {v}' for n,v in after.items() if n in before and before[n]!=v]
    removed=[f'/{n}' for n in before if n not in after]
    e=discord.Embed(title='⚜️ Nouveautés de GeoNet',colour=0xD4AF37,
        description='Le catalogue de commandes a évolué. Utilise-les dans les salons accessibles de Rebirth. Tu peux te désabonner avec `/notifications` → Désactiver.')
    for name,lines in [('🆕 Nouvelles commandes',added),('🔧 Commandes modifiées',changed),('🗃️ Commandes retirées',removed)]:
        # Avoid oversized Discord fields if many commands change at once.
        buf=''
        for line in lines:
            if len(buf)+len(line)+1>1000:
                e.add_field(name=name,value=buf,inline=False); buf=''
            buf+=(('\n' if buf else '')+line)
        if buf: e.add_field(name=name,value=buf,inline=False)
    if any(n in after and before.get(n)!=after[n] for n in ('encyclopedie','monstre','objet','materiau')):
        e.add_field(name='📖 Encyclopédie royale',value=RELEASE_NOTES,inline=False)
    if any(n in after and before.get(n)!=after[n] for n in ('soutenir','donation','financement','mes_dons','bilan_financier')):
        e.add_field(name='💎 Soutien Rebirth',value='Soutien facultatif : objectif mensuel de 100 €, compteur de paiements vérifiés et reconnaissance au choix. Aucun accès communautaire payant.',inline=False)
    if 'photo_monstre' in after and before.get('photo_monstre')!=after['photo_monstre']:
        e.add_field(name='📸 Photos du bestiaire',value='Propose une première ou une meilleure capture avec /photo_monstre. Seul le propriétaire peut valider un remplacement.',inline=False)
    e.set_footer(text='⚜️ Rebirth • /guide pour le guide complet')
    return e


def install(base):
    db,tree,client=base.db,base.tree,base.client
    migrate(db)
    lock=asyncio.Lock()

    async def manual_guide(i):
        # Only user-triggered sends; no unsolicited welcome messages.
        try:
            await i18n.dm(i.user,embed=guide_embed(base,i.user),allowed_mentions=discord.AllowedMentions.none())
        except discord.HTTPException:
            return False
        remember(db,i.guild_id,i.user.id,catalogue(base))
        return True

    @tree.command(name='aide',description='Consulter le guide des commandes et leur utilisation')
    async def aide(i:discord.Interaction):
        await i18n.send(i,embed=guide_embed(base,i.user),ephemeral=True)

    @tree.command(name='guide',description='Recevoir le guide des commandes par message privé')
    async def guide(i:discord.Interaction):
        await i.response.defer(ephemeral=True)
        async with lock: ok=await manual_guide(i)
        await i18n.followup(i,'Guide envoyé en MP. /notifications pour t’abonner aux nouveautés.' if ok else 'MP indisponible. Voici le guide via /aide ; vérifie tes paramètres Discord.',ephemeral=True)

    @tree.command(name='notifications',description='Gérer les messages privés de nouveautés de Rebirth')
    @app_commands.choices(action=[app_commands.Choice(name='Activer (guide + nouveautés par MP)',value='on'),app_commands.Choice(name='Désactiver',value='off'),app_commands.Choice(name='Consulter mon abonnement',value='status')])
    async def notifications(i:discord.Interaction,action:app_commands.Choice[str]):
        await i.response.defer(ephemeral=True)
        gid,uid=i.guild_id,i.user.id
        async with lock:
            enabled,known=current(db,gid,uid)
            if action.value=='off':
                set_enabled(db,gid,uid,False); text='Notifications privées désactivées. Tu peux toujours utiliser /aide et /guide.'
            elif action.value=='status':
                text='Notifications privées : '+('activées' if enabled else 'désactivées')+'.'
            else:
                set_enabled(db,gid,uid,True)
                if known is None or known!=catalogue(base):
                    ok=await manual_guide(i)
                    text='Abonnement activé. Guide envoyé en MP.' if ok else 'Abonnement activé, mais MP inaccessible. Consulte /aide et réessaie avec /guide après avoir vérifié tes paramètres.'
                else: text='Abonnement activé. Tu recevras uniquement les changements du catalogue.'
        await i18n.followup(i,text,ephemeral=True)

    @tree.command(name='nouveautes',description='Consulter les nouveautés récentes du bot')
    async def nouveautes(i:discord.Interaction):
        e=discord.Embed(title='⚜️ Nouveautés de Rebirth',description=RELEASE_NOTES,colour=0xD4AF37)
        e.add_field(name='💎 Soutien Rebirth',value='Soutien facultatif : objectif mensuel de 100 €, compteur de paiements vérifiés et reconnaissance au choix. Aucun accès communautaire payant.',inline=False)
        e.add_field(name='📸 Photos du bestiaire',value='Propose une première ou une meilleure capture avec /photo_monstre. Seul le propriétaire peut valider un remplacement.',inline=False)
        e.add_field(name='🏰 Guide des salons',value='Utilise /salons pour explorer les catégories et les guides de chaque salon accessible.',inline=False)
        e.add_field(name='Guide',value='`/aide` : consulter • `/guide` : recevoir en MP • `/notifications` : gérer tes préférences.',inline=False)
        await i18n.send(i,embed=e,ephemeral=True)

    async def deliver_updates():
        g=client.get_guild(base.GID)
        if g is None: return
        commands=catalogue(base); key=fingerprint(commands)
        # Only members who explicitly subscribed and already received a guide.
        rows=db.execute('SELECT uid FROM rebirth_dm_preferences WHERE guild_id=? AND enabled=1 AND known IS NOT NULL',(g.id,)).fetchall()
        counts={'sent':0,'blocked':0,'failed':0}
        for (uid,) in rows:
            member=g.get_member(uid)
            if member is None or member.bot: continue
            if not (member.guild_permissions.manage_guild or base.has_any(member,[base.MEMBER]+base.MOD+base.PROJECT+[base.ORDER[7]])): continue
            async with lock:
                enabled,known=current(db,g.id,uid)
                if not enabled or known is None or known==commands: continue
                if not claim(db,g.id,uid,key): continue
                try:
                    await i18n.dm(member,embed=updates_embed(known,commands),allowed_mentions=discord.AllowedMentions.none())
                except discord.Forbidden:
                    finish(db,g.id,uid,key,'blocked'); counts['blocked']+=1
                except discord.HTTPException:
                    finish(db,g.id,uid,key,'failed'); counts['failed']+=1
                else:
                    finish(db,g.id,uid,key,'sent',commands); counts['sent']+=1
            await asyncio.sleep(2)
        print(f'Rebirth : notifications — {counts}',flush=True)

    return deliver_updates
