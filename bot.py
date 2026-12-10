import os, json, sqlite3, argparse, getpass, asyncio
from pathlib import Path
import discord
from discord import app_commands
from dotenv import load_dotenv
BASE=Path(__file__).resolve().parent
load_dotenv(BASE/'.env')
P=argparse.ArgumentParser(); P.add_argument('mode',choices=['install','run','audit','dry-run']); args=P.parse_args()
CONFIG={
 '01・ACCUEIL': [('bienvenue-welcome','read'),('reglement-rules','read'),('annonces','read'),('choisir-ses-roles','read'),('liens-utiles','read')],
 '02・COMMUNAUTÉ': [('general-fr','text'),('general-en','text'),('presentations','text'),('captures-et-videos','text'),('Taverne','voice')],
 '03・GEONET MULTI': [('etat-du-multi','read'),('recherche-joueurs','forum'),('sessions-coop','text'),('entraide-quetes','forum'),('evenements','text'),('Groupe 1','voice'),('Groupe 2','voice'),('Groupe 3','voice')],
 '04・GUIDES': [('bien-debuter','read'),('installation-ps3','forum'),('installation-rpcs3','forum'),('configuration-geonet','forum'),('assistance-technique','forum')],
 '05・ENCYCLOPÉDIE': [('armes-et-builds','forum'),('quetes-et-rangs-gr','forum'),('monstres-et-butins','forum'),('georama','forum')],
 '06・RESTAURATION': [('presentation-projet','read'),('feuille-de-route','read'),('contenus-japonais','forum'),('patch-notes','read'),('compatibilite','forum'),('validations','read')],
 '07・PARTICIPATION': [('suggestions','forum'),('rapports-de-bugs','forum'),('rapports-de-tests','forum'),('beta-tests','text')],
 '08・MÉGANE': [('lives-et-actualites','read'),('creations-communautaires','text')],
 '09・STAFF': [('staff','text'),('journal-moderation','text'),('signalements-prives','text')]
}
SELF=['Français','English','PS3','RPCS3','Notifications multi','Notifications projet','Notifications lives']
ROLES={'Modérateur':0xe67e22,'Développeur':0x9b59b6,'Bêta-testeur':0x3498db,'Contributeur':0x1abc9c,**{r:0x95a5a6 for r in SELF}}
MESSAGES={'bienvenue-welcome':'Bienvenue à WKC II — Rebirth ! Communauté indépendante PS3 / RPCS3. Utilisez /roles pour personnaliser votre profil, /aide pour les commandes. Welcome! Use /roles and /aide.', 'reglement-rules':'Respect, entraide, aucun harcèlement ni spam. Pas de partage d’ISO, de mots de passe ou de données privées. Respect others; no harassment, spam, piracy or private data. Signalez les problèmes au staff.', 'choisir-ses-roles':'Utilisez /roles pour choisir ou retirer vos rôles. Use /roles to toggle your roles.', 'etat-du-multi':'GeoNet de Yuvi : état non vérifié automatiquement. Consultez les annonces de la source officielle du projet. Les guildes ne sont pas disponibles dans le périmètre actuel.', 'presentation-projet':'Restauration communautaire des contenus japonais 1.02 à 1.15. Aucun partenariat officiel avec Yuvi présumé.', 'feuille-de-route':'Analyse des versions JP, quêtes, équipements, Géorama, compatibilité FR/EU/US, tests PS3/RPCS3. Statuts à renseigner avec preuves. /roadmap pour les mises à jour.', 'bien-debuter':'Choisissez votre plateforme avec /roles. Consultez les guides et utilisez une copie personnelle du jeu. Les procédures exactes GeoNet doivent être validées avant publication.', 'liens-utiles':'RPCS3 : https://rpcs3.net/ — Les liens GeoNet et patchs seront ajoutés après vérification par le staff.'}
# V2: retain legacy names as stable migration keys.
OLD_CONFIG=CONFIG
CAT_NAMES=['🏰・PORTES DE BALANDOR','🌍・COMMUNAUTÉ GEONET','⚔️・TABLEAU DES QUÊTES','📚・ARCHIVES ROYALES','📖・ENCYCLOPÉDIE','🔥・PROJET REBIRTH','🧪・PARTICIPATION','🎥・MÉGANE','🔒・CONSEIL ROYAL']
ICONS=['👋 📜 📣 🎭 🔗','💬 💬 🤝 📸 🍻','🌐 🔎 ⚔️ 🛡️ 📅 🎙️ 🎙️ 🎙️','🧭 🎮 💻 🌐 🆘','🗡️ 🏆 💎 🏡','📌 🚧 🔓 📝 ⚙️ ✅','💡 🐛 🧪 🔬','🎥 🎨','👑 🛡️ 🔒']
LABELS={'general-fr':'place-du-village-fr','general-en':'village-square-en','presentations':'presente-ton-avatar','captures-et-videos':'souvenirs-d-aventure','Taverne':'La Taverne','Groupe 1':'Expédition I','Groupe 2':'Expédition II','Groupe 3':'Expédition III','feuille-de-route':'avancement-rebirth'}
CHANNEL_NAMES={n:f'{emoji}・{LABELS.get(n,n)}' for (_,chs),icons in zip(OLD_CONFIG.items(),ICONS) for (n,_),emoji in zip(chs,icons.split())}
CATEGORY_NAMES=dict(zip(OLD_CONFIG,CAT_NAMES))
ROLE_NAMES={'Modérateur':'🛡️ Modérateur','Développeur':'⚙️ Développeur Rebirth','Bêta-testeur':'🧪 Bêta-testeur','Contributeur':'📖 Contributeur','Français':'🇫🇷 Français','English':'🇬🇧 English','PS3':'🎮 Joueur PS3','RPCS3':'💻 Joueur RPCS3','Notifications multi':'⚔️ Notifications multi','Notifications projet':'📢 Notifications Rebirth','Notifications lives':'🎥 Notifications lives'}
ENTRY='🌱 Nouvel aventurier'; MEMBER='⚔️ Aventurier GeoNet'
EXTRA={'👑 Fondateur':0xe74c3c,'⚜️ Administrateur':0xe67e22,'🏆 Chevalier vétéran':0xf1c40f,'📖 Équipe Traduction':0x1abc9c,ENTRY:0x95a5a6,MEMBER:0x2ecc71,'🇯🇵 日本語':0xe74c3c,'🤖 Automate':0x607d8b}
COLORS=[0x3498db,0x9b59b6,0xe91e63,0x1abc9c,0x3498db,0x7289da,0x5865f2,0x2ecc71,0xf1c40f,0xe67e22,0xe91e63]
ROLES={**dict(zip(ROLE_NAMES.values(),COLORS)),**EXTRA}
SELF=[ROLE_NAMES[x] for x in SELF]+['🇯🇵 日本語']
COUNTRY_REACTIONS={'🇫🇷':'🇫🇷 FR','🇺🇸':'🇺🇸 US','🇯🇵':'🇯🇵 JP'}
for obsolete in ('🇫🇷 Français','🇬🇧 English','🇯🇵 日本語'): ROLES.pop(obsolete,None)
ROLE_NAMES={k:v for k,v in ROLE_NAMES.items() if k not in ('Français','English')}
SELF=[n for n in SELF if n in ROLES]
ROLES.update({name:0x95a5a6 for name in COUNTRY_REACTIONS.values()})
CONFIG={CATEGORY_NAMES[k]:[(CHANNEL_NAMES[n],t) for n,t in chs] for k,chs in OLD_CONFIG.items()}
CONFIG[CAT_NAMES[3]] += [('🎫・ouvrir-un-ticket','read')]
CONFIG[CAT_NAMES[5]] += [('🇫🇷・traduction-francaise','forum'),('📦・patchs-et-telechargements','read')]
# V3: descending hierarchy, cosmetic roles below membership.
ORDER=['👑 Fondateur','⚜️ Administrateur','🛡️ Modérateur','⚙️ Développeur Rebirth','📖 Équipe Traduction','📖 Contributeur','🧪 Bêta-testeur','🏆 Chevalier vétéran',MEMBER,ENTRY,*SELF,*COUNTRY_REACTIONS.values(),'🤖 Automate']
ADMIN=ORDER[:2]; MOD=ORDER[:3]; PROJECT=ORDER[3:7]; ROADMAP=ADMIN+ORDER[3:5]
REACTIONS=dict(zip(['🎮','💻','⚔️','📢','🎥'],SELF))
ROLE_FLAGS={ORDER[0]:('manage_guild','manage_channels','manage_roles','manage_messages','manage_threads','moderate_members','kick_members','ban_members','view_audit_log'),ORDER[1]:('manage_guild','manage_channels','manage_messages','manage_threads','moderate_members','kick_members','ban_members','view_audit_log'),ORDER[2]:('manage_messages','manage_threads','moderate_members','kick_members')}
def desired_permissions(name): return discord.Permissions(**{x:True for x in ROLE_FLAGS.get(name,())})
def has_any(member,names): return any(r.name in names for r in member.roles)
MESSAGES['choisir-ses-roles']='Réagis au panneau ci-dessous pour choisir tes rôles. Retire ta réaction pour retirer le rôle.'
MESSAGES['bienvenue-welcome']='Bienvenue à WKC II — Rebirth ! Accepte le règlement puis choisis tes rôles par réaction.'
MESSAGES['bien-debuter']='Choisis ta plateforme par réaction dans le salon des rôles. Consulte les guides.'
if args.mode=='dry-run':
 print(json.dumps({'roles_top_to_bottom':ORDER,'role_permissions':ROLE_FLAGS,'reactions':REACTIONS,'country_reactions':COUNTRY_REACTIONS,'categories':CONFIG},ensure_ascii=False,indent=2)); raise SystemExit
TOKEN=os.getenv('DISCORD_TOKEN'); GID=int(os.getenv('DISCORD_GUILD_ID','0'))
if not TOKEN or not GID: raise SystemExit('Configurez .env (DISCORD_TOKEN et DISCORD_GUILD_ID).')
class RebirthTree(app_commands.CommandTree):
 async def interaction_check(self,i):
  if i.guild and i.guild.id==GID and (i.user.guild_permissions.manage_guild or has_any(i.user,[MEMBER]+MOD+PROJECT+[ORDER[7]])): return True
  await i.response.send_message('Accepte le règlement pour accéder aux commandes.',ephemeral=True); return False
intents=discord.Intents.default(); intents.members=True; intents.reactions=True
client=discord.Client(intents=intents,allowed_mentions=discord.AllowedMentions.none()); tree=RebirthTree(client); target=discord.Object(id=GID)
db=sqlite3.connect(Path(os.getenv("RAILWAY_VOLUME_MOUNT_PATH", str(BASE))) / "community.sqlite3"); db.executescript('CREATE TABLE IF NOT EXISTS profiles(uid INTEGER PRIMARY KEY,pseudo TEXT,platform TEXT,gr INTEGER); CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY,owner INTEGER,platform TEXT,activity TEXT,horaire TEXT,capacity INTEGER,closed INTEGER DEFAULT 0); CREATE TABLE IF NOT EXISTS members(sid INTEGER,uid INTEGER,PRIMARY KEY(sid,uid)); CREATE TABLE IF NOT EXISTS roadmap(id INTEGER PRIMARY KEY,feature TEXT,status TEXT,proof TEXT);')
def staff(i): return i.user.guild_permissions.manage_guild or has_any(i.user,MOD)
async def reply(i,t,private=True): await i.response.send_message(t[:1900],ephemeral=private,allowed_mentions=discord.AllowedMentions.none())
@tree.command(name='aide',description='Commandes / Commands')
async def aide(i:discord.Interaction): await reply(i,'/roles • /profil • /joueurs • /groupe • /rejoindre • /quitter • /fermer • /sessions • /suggestion • /bug • /roadmap • /geonet • /supprimer_profil')
@tree.command(name='roles',description='Trouver le panneau de réactions')
async def roles(i:discord.Interaction):
 ch=discord.utils.get(i.guild.text_channels,name=CHANNEL_NAMES['choisir-ses-roles'])
 await reply(i,'Choisis tes rôles par réaction : '+(ch.mention if ch else 'salon des rôles'))
@tree.command(name='profil',description='Publier son profil joueur / Publish player profile')
@app_commands.choices(plateforme=[app_commands.Choice(name=x,value=x) for x in ('PS3','RPCS3')])
async def profil(i:discord.Interaction,pseudo:str,plateforme:app_commands.Choice[str],gr:app_commands.Range[int,0,100]):
 db.execute('INSERT OR REPLACE INTO profiles VALUES(?,?,?,?)',(i.user.id,pseudo[:60],plateforme.value,gr)); db.commit(); await reply(i,'Profil public enregistré. /supprimer_profil pour le retirer.')
@tree.command(name='supprimer_profil',description='Effacer son profil')
async def supprimer(i:discord.Interaction): db.execute('DELETE FROM profiles WHERE uid=?',(i.user.id,)); db.commit(); await reply(i,'Profil supprimé.')
@tree.command(name='joueurs',description='Consulter les profils publics')
async def joueurs(i:discord.Interaction): await reply(i,'\n'.join(f'{p} — {s} — GR {g}' for p,s,g in db.execute('SELECT pseudo,platform,gr FROM profiles LIMIT 25')) or 'Aucun profil.')
@tree.command(name='groupe',description='Créer une session GeoNet / Create a session')
@app_commands.choices(plateforme=[app_commands.Choice(name=x,value=x) for x in ('PS3','RPCS3')])
async def groupe(i:discord.Interaction,plateforme:app_commands.Choice[str],activite:str,horaire:str,places:app_commands.Range[int,2,6]):
 c=db.execute('INSERT INTO sessions(owner,platform,activity,horaire,capacity) VALUES(?,?,?,?,?)',(i.user.id,plateforme.value,activite[:150],horaire[:80],places)); sid=c.lastrowid; db.execute('INSERT INTO members VALUES(?,?)',(sid,i.user.id)); db.commit(); await reply(i,f'⚔️ Session #{sid} — {plateforme.value}\n{activite[:150]} — {horaire[:80]}\n1/{places} • /rejoindre {sid}',False)
@tree.command(name='sessions',description='Lister les sessions ouvertes')
async def sessions(i:discord.Interaction): await reply(i,'\n'.join(f'#{s} {p} | {a} | {h} | {n}/{c}' for s,p,a,h,c,n in db.execute('SELECT s.id,platform,activity,horaire,capacity,(SELECT COUNT(*) FROM members WHERE sid=s.id) FROM sessions s WHERE closed=0 ORDER BY id DESC LIMIT 15')) or 'Aucune session.')
@tree.command(name='rejoindre',description='Rejoindre une session')
async def rejoindre(i:discord.Interaction,id:int):
 s=db.execute('SELECT capacity,closed FROM sessions WHERE id=?',(id,)).fetchone(); n=db.execute('SELECT COUNT(*) FROM members WHERE sid=?',(id,)).fetchone()[0]
 if not s or s[1] or n>=s[0]: return await reply(i,'Session fermée, pleine ou inexistante.')
 db.execute('INSERT OR IGNORE INTO members VALUES(?,?)',(id,i.user.id)); db.commit(); await reply(i,f'Inscription session #{id} enregistrée.')
@tree.command(name='quitter',description='Quitter une session')
async def quitter(i:discord.Interaction,id:int):
 s=db.execute('SELECT owner FROM sessions WHERE id=?',(id,)).fetchone()
 if s and s[0]==i.user.id: return await reply(i,'Hôte : utilisez /fermer.')
 db.execute('DELETE FROM members WHERE sid=? AND uid=?',(id,i.user.id)); db.commit(); await reply(i,'Inscription retirée.')
@tree.command(name='fermer',description='Fermer sa session')
async def fermer(i:discord.Interaction,id:int):
 s=db.execute('SELECT owner FROM sessions WHERE id=?',(id,)).fetchone()
 if not s or (s[0]!=i.user.id and not staff(i)): return await reply(i,'Non autorisé.')
 db.execute('UPDATE sessions SET closed=1 WHERE id=?',(id,)); db.commit(); await reply(i,'Session fermée.')
async def forum_post(i,name,title,body):
 ch=discord.utils.get(i.guild.forums,name=CHANNEL_NAMES.get(name,name))
 if not ch or not ch.permissions_for(i.user).view_channel or not ch.permissions_for(i.user).send_messages: return await reply(i,'Forum inaccessible.')
 await i.response.defer(ephemeral=True); result=await ch.create_thread(name=title[:100],content=f'Auteur Discord : {i.user.id}\n{body[:1700]}',allowed_mentions=discord.AllowedMentions.none()); await i.followup.send(f'Publié : {result.thread.jump_url}',ephemeral=True)
@tree.command(name='suggestion',description='Proposer une fonctionnalité')
async def suggestion(i:discord.Interaction,titre:str,description:str): await forum_post(i,'suggestions',titre,description)
@tree.command(name='bug',description='Signaler un bug sans données privées')
async def bug(i:discord.Interaction,titre:str,plateforme:str,version:str,reproduction:str): await forum_post(i,'rapports-de-bugs',titre,f'Plateforme : {plateforme}\nVersion/région : {version}\nReproduction et résultat : {reproduction}')
@tree.command(name='roadmap',description='Consulter les statuts du projet')
async def roadmap(i:discord.Interaction): await reply(i,'\n'.join(f'{f} — {s}\n{p}' for f,s,p in db.execute('SELECT feature,status,proof FROM roadmap ORDER BY id DESC LIMIT 15')) or 'Aucun statut vérifié publié.')
@tree.command(name='roadmap_maj',description='Staff : publier un état documenté')
@app_commands.choices(statut=[app_commands.Choice(name=x,value=x) for x in ('Identifié','Analyse','En cours','En test','Validé','Bloqué')])
async def roadmap_maj(i:discord.Interaction,fonctionnalite:str,statut:app_commands.Choice[str],preuve:str):
 if not (i.user.guild_permissions.manage_guild or has_any(i.user,ROADMAP)): return await reply(i,'Réservé à la direction et aux responsables projet.')
 db.execute('DELETE FROM roadmap WHERE feature=?',(fonctionnalite,)); db.execute('INSERT INTO roadmap(feature,status,proof) VALUES(?,?,?)',(fonctionnalite[:100],statut.value,preuve[:300])); db.commit(); await reply(i,'État publié dans /roadmap.')
@tree.command(name='geonet',description='Informations GeoNet')
async def geonet(i:discord.Interaction): await reply(i,'GeoNet de Yuvi : état non vérifié. Ce bot organise les sessions Discord et ne se connecte pas au jeu. Pas de guildes dans le périmètre actuel.')
db.execute('CREATE TABLE IF NOT EXISTS reaction_panel(guild_id INTEGER PRIMARY KEY,channel_id INTEGER,message_id INTEGER)'); db.commit()
db.execute('CREATE TABLE IF NOT EXISTS country_panel(guild_id INTEGER PRIMARY KEY,channel_id INTEGER,message_id INTEGER)'); db.commit()
def find_role(g,name):
 matches=[r for r in g.roles if r.name==name and not r.managed]
 return matches[0] if len(matches)==1 else None
class Welcome(discord.ui.View):
 def __init__(self): super().__init__(timeout=None)
 @discord.ui.button(label='Accepter le règlement',emoji='📜',style=discord.ButtonStyle.success,custom_id='wkc:v2:accept')
 async def accept(self,i,button):
  if not i.guild or i.guild.id!=GID: return await reply(i,'Serveur non autorisé.')
  r=find_role(i.guild,MEMBER); e=find_role(i.guild,ENTRY)
  if not r or not e: return await reply(i,'Installation incomplète.')
  if r.managed or r.permissions.value or r>=i.guild.me.top_role or e.managed or e.permissions.value or e>=i.guild.me.top_role: return await reply(i,'Rôle non sécurisé : contacte le staff.')
  await i.response.defer(ephemeral=True)
  await i.user.add_roles(r,reason='Règlement accepté')
  if e in i.user.roles: await i.user.remove_roles(e,reason='Règlement accepté')
  await i.followup.send('Bienvenue à Balandor ! Choisis tes rôles dans le salon dédié.',ephemeral=True)
async def reaction_change(payload,add):
 if payload.guild_id!=GID or payload.user_id==client.user.id: return
 row=db.execute('SELECT channel_id,message_id FROM reaction_panel WHERE guild_id=?',(GID,)).fetchone()
 if row==(payload.channel_id,payload.message_id): mapping=REACTIONS
 else:
  row=db.execute('SELECT channel_id,message_id FROM country_panel WHERE guild_id=?',(GID,)).fetchone()
  if row!=(payload.channel_id,payload.message_id): return
  mapping=COUNTRY_REACTIONS
 name=mapping.get(str(payload.emoji))
 if not name: return
 g=client.get_guild(GID)
 if not g: return
 try:
  m=getattr(payload,'member',None) or await g.fetch_member(payload.user_id)
  r=find_role(g,name)
  if m.bot or not r or r.permissions.value or r.managed or r>=g.me.top_role: return
  if add and not (has_any(m,[MEMBER]+MOD+PROJECT+[ORDER[7]]) or m.guild_permissions.manage_guild): return
  if add: await m.add_roles(r,reason='Réaction WKC')
  else: await m.remove_roles(r,reason='Réaction retirée WKC')
 except (discord.Forbidden,discord.NotFound,discord.HTTPException) as e: print('Réaction WKC:',e,flush=True)
@client.event
async def on_raw_reaction_add(payload): await reaction_change(payload,True)
@client.event
async def on_raw_reaction_remove(payload): await reaction_change(payload,False)
async def reaction_panel(ch):
 marker='[WKC V3 roles]'
 msg=None
 async for m in ch.history(limit=None):
  if m.author.id==client.user.id and m.content=='[WKC V2 roles]': await m.edit(view=None,embed=discord.Embed(title='Ancien panneau — utilise les réactions du nouveau panneau.'))
  if m.author.id==client.user.id and m.content==marker: msg=m
 embed=discord.Embed(title='🎭 Choisis tes rôles',description='\n'.join(f'{e} — {n}' for e,n in REACTIONS.items())+'\n\nRetire ta réaction pour retirer le rôle.',colour=0xD4AF37)
 if msg: await msg.edit(embed=embed)
 else: msg=await ch.send(marker,embed=embed)
 for e in REACTIONS: await msg.add_reaction(e)
 db.execute('INSERT OR REPLACE INTO reaction_panel VALUES(?,?,?)',(GID,ch.id,msg.id)); db.commit()
 marker='[WKC V2.2 countries]'
 msg=None
 async for m in ch.history(limit=None):
  if m.author.id==client.user.id and m.content==marker: msg=m
 embed=discord.Embed(title='🌍 Choisis ton pays',description='Sélection facultative, sans privilège.\n\n'+'\n'.join(f'{name}' for name in COUNTRY_REACTIONS.values())+'\n\nRetire ta réaction pour retirer le rôle.',colour=0xD4AF37)
 if msg: await msg.edit(embed=embed)
 else: msg=await ch.send(marker,embed=embed)
 for e in COUNTRY_REACTIONS: await msg.add_reaction(e)
 db.execute('INSERT OR REPLACE INTO country_panel VALUES(?,?,?)',(GID,ch.id,msg.id)); db.commit()
class Ticket(discord.ui.View):
 def __init__(self): super().__init__(timeout=None)
 @discord.ui.button(label='Ouvrir un ticket',emoji='🎫',style=discord.ButtonStyle.primary,custom_id='wkc:v2:ticket')
 async def open_ticket(self,i,button):
  if not i.guild or i.guild.id!=GID: return await reply(i,'Serveur non autorisé.')
  if not has_any(i.user,[MEMBER]+PROJECT+[ORDER[7]]) and not staff(i): return await reply(i,'Accepte le règlement.')
  await i.response.defer(ephemeral=True)
  g=i.guild; name=f'ticket-{i.user.id}'; existing=discord.utils.get(g.text_channels,name=name)
  if existing: return await i.followup.send('Un ticket existe déjà : '+existing.mention,ephemeral=True)
  ow={g.default_role:discord.PermissionOverwrite(view_channel=False),i.user:discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True),g.me:discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True)}
  for n in MOD:
   r=find_role(g,n)
   if r: ow[r]=discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True)
  ch=await g.create_text_channel(name,overwrites=ow,reason='Ticket demandé par le membre'); await ch.send('Décris ton problème sans mot de passe ni donnée privée. Le staff pourra archiver le ticket manuellement.')
  await i.followup.send('Ticket créé : '+ch.mention,ephemeral=True)
@client.event
async def on_member_join(m):
 if m.guild.id==GID and not m.bot:
  r=find_role(m.guild,ENTRY)
  if r and not r.managed and not r.permissions.value and r<m.guild.me.top_role: await m.add_roles(r,reason='Accueil Rebirth')
  else: print('ERREUR accueil : rôle absent ou non sécurisé',flush=True)
async def panel(ch,key,description,view):
 marker='[WKC V2 '+key+']'
 async for m in ch.history(limit=None):
  if m.author.id==client.user.id and m.content==marker: return
 await ch.send(marker,embed=discord.Embed(title=description,colour=0xD4AF37),view=view)
started=False
failed=False
@client.event
async def on_ready():
 global started,failed
 if started:return
 started=True
 try:
  g=client.get_guild(GID)
  if g is None: raise RuntimeError('Bot absent du serveur cible.')
  if args.mode in ('install','audit'):
   from rebirth_update import update
   await update(g,client,db,globals(),apply=args.mode=='install')
  if args.mode=='run':
   tree.copy_global_to(guild=target); await tree.sync(guild=target); print('Commandes synchronisées.',flush=True)
  if args.mode=='run':
   client.add_view(Welcome()); client.add_view(Ticket()); print('Bot actif V2.8.',flush=True)
 except Exception:
  import traceback; failed=True; traceback.print_exc(); await client.close(); return
 if args.mode!='run': await client.close()
if __name__=='__main__':
 client.run(TOKEN,log_level=30)
 if failed: raise SystemExit(1)
