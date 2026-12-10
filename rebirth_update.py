"""WKC V2.8 : audit et réparation des ressources connues uniquement."""
import asyncio, json, sqlite3
from datetime import datetime
from pathlib import Path
import discord
from rebirth_textes import TOPICS, RULES, RULES_ID, key

REGIONS={
 '🇫🇷 FR': {'FR','France','Français','🇫🇷 France','🇫🇷 Français'},
 '🇺🇸 US': {'US','USA','États-Unis','🇺🇸 États-Unis'},
 '🇯🇵 JP': {'JP','Japon','日本語','🇯🇵 Japon','🇯🇵 日本語'},
}
OBSOLETE={'English','🇬🇧 English','🇧🇪 Belgique','🇨🇭 Suisse','🇨🇦 Canada','🇬🇧 Royaume-Uni','🇩🇪 Allemagne','🇪🇸 Espagne','🇮🇹 Italie','🇵🇹 Portugal','🇳🇱 Pays-Bas','🇱🇺 Luxembourg','🇦🇺 Australie','🇧🇷 Brésil'}

def signature(ow):
 return {str(r.id):tuple(p.value for p in o.pair()) for r,o in ow.items()}

def snapshot(r):
 return dict(id=r.id,name=r.name,position=r.position,color=r.colour.value,permissions=r.permissions.value,managed=r.managed)

async def update(g,client,db,b,apply):
 base=b['BASE']; order=b['ORDER']; colors=b['ROLES']; mod=b['MOD']; project=b['PROJECT']; admin=b['ADMIN']; member=b['MEMBER']; entry=b['ENTRY']; veteran=order[7]; me=g.me
 log=[]; errors=[]
 def report(state,what):
  print(f'{state} | {what}',flush=True); log.append(dict(state=state,detail=what))
  if state=='ERREUR': errors.append(what)
 stamp=datetime.now().strftime('%Y%m%d-%H%M%S-%f')
 def save(): (base/f'rapport-v28-{stamp}.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),encoding='utf-8')
 try:
  roles=await g.fetch_roles(); channels=await g.fetch_channels(); members=[m async for m in g.fetch_members(limit=None)]
  all_overrides={r.id for ch in channels for r in ch.overwrites if isinstance(r,discord.Role)}
  if not me: raise RuntimeError('Membre bot absent')
  top=next(r for r in roles if r.id==me.top_role.id)
  needed={'manage_roles','manage_channels','view_channel','send_messages','read_message_history','add_reactions','embed_links','manage_messages',*(p for ps in b['ROLE_FLAGS'].values() for p in ps)}
  missing=[p for p in sorted(needed) if not getattr(me.guild_permissions,p)]
  if missing: raise RuntimeError('Permissions bot manquantes : '+', '.join(missing))
  aliases={n:{n,n.split(' ',1)[-1]} for n in order}
  for old,new in b['ROLE_NAMES'].items(): aliases[new].add(old)
  for n,a in REGIONS.items(): aliases[n].update(a)
  selected={}; merges={}; drops=[]; used=set()
  cosmetic=set(b['REACTIONS'].values())|set(b['COUNTRY_REACTIONS'].values())|{'🤖 Automate'}
  def safe(r): return not r.managed and not r.is_default() and r<top
  def droppable(r): return safe(r) and not r.permissions.value and r.id not in all_overrides
  for n in order:
   if any(r.managed and r.name==n for r in roles): report('INFO','Rôle géré par une intégration (non modifié) : '+n)
   matches=[r for r in roles if r.name in aliases[n] and not r.is_default() and not r.managed]
   if any(r.id in used for r in matches): raise RuntimeError('Alias ambigu : '+n)
   used.update(r.id for r in matches)
   if any(not safe(r) for r in matches): raise RuntimeError('Place le véritable rôle du bot au-dessus de '+n)
   matches.sort(key=lambda r:(r.name!=n,r.id))
   keep=matches[0] if matches else None
   dup=matches[1:]
   if dup and (n not in cosmetic or any(not droppable(r) for r in matches)):
    report('ERREUR',f'Doublon sensible : {n} — IDs {[r.id for r in matches]}. Aucun transfert automatique.')
   selected[n]=keep; merges[n]=dup
   good=keep and keep.name==n and keep.colour.value==colors[n] and keep.permissions==b['desired_permissions'](n) and not dup
   report('OK' if good else 'À CORRIGER',n)
   if n in mod:
    report('INFO',n+' titulaires : '+(', '.join(f'{m} ({m.id})' for m in members if keep and keep in m.roles) or 'aucun'))
  for r in roles:
   if r.name in OBSOLETE and r.id not in used:
    if droppable(r): drops.append(r); report('À CORRIGER','Ancien pays/langue : '+r.name)
    else: report('ERREUR','Ancien rôle non supprimable sans risque : '+r.name)
   if r.id not in used and r.permissions.administrator and not r.managed and not r.is_default(): report('INFO','Rôle externe Administrateur, non modifié : '+r.name)
  current=[n for n in order if selected[n]]
  actual=sorted(current,key=lambda n:selected[n],reverse=True)
  report('OK' if actual==current and len(current)==len(order) else 'À CORRIGER','Ordre des rôles : '+ ' > '.join(actual))
  # Existing channels only: never replace/delete channels, retain their IDs and messages.
  cats={}; plan=[]; oldnames={v:k for k,v in b['CHANNEL_NAMES'].items()}
  for old,catname in b['CATEGORY_NAMES'].items():
   candidates=[ch for ch in channels if isinstance(ch,discord.CategoryChannel) and ch.name in (old,catname)]
   if len(candidates)!=1:
    report('ERREUR',f'Catégorie absente/ambiguë : {catname}'); continue
   cat=candidates[0]; cats[catname]=cat
   for cname,kind in b['CONFIG'][catname]:
    candidates=[ch for ch in channels if getattr(ch,'category_id',None)==cat.id and ch.name in (cname,oldnames.get(cname,cname))]
    if len(candidates)!=1:
     report('ERREUR',f'Salon absent/ambigu : {cname}'); continue
    ch=candidates[0]; expected={'voice':discord.VoiceChannel,'forum':discord.ForumChannel,'read':discord.TextChannel,'text':discord.TextChannel}[kind]
    if not isinstance(ch,expected): report('ERREUR','Type différent : '+cname); continue
    plan.append((catname,cname,kind,ch))
  known_ids={ch.id for _,_,_,ch in plan}
  for ch in channels:
   if getattr(ch,'category_id',None) in {c.id for c in cats.values()} and ch.id not in known_ids:
    report('INFO','Salon hors périmètre : '+ch.name+' (peut hériter des droits de la catégorie si synchronisé)')
  # Missing channels must not prevent unrelated corrections. Ambiguous roles must.
  if any('Doublon sensible' in e or 'Ancien rôle non supprimable' in e for e in errors): raise RuntimeError('Résoudre les rôles signalés avant application.')
  if not apply: report('INFO','Simulation : aucun changement Discord.'); return
  print('\nLes permissions des catégories/salons Rebirth reconnus seront harmonisées (y compris les exceptions personnalisées). Vérifie les titulaires du staff. Les salons inconnus ne sont pas édités directement ; ceux synchronisés peuvent hériter des droits de leur catégorie.',flush=True)
  if await asyncio.to_thread(input,'Appliquer ? Tape OUI : ')!='OUI': report('INFO','Annulé'); return
  backup=dict(guild_id=g.id,roles=[dict(snapshot(r),members=[m.id for m in members if r in m.roles]) for r in roles],channels=[dict(id=c.id,name=c.name,topic=getattr(c,'topic',None),overwrites=signature(c.overwrites)) for c in channels])
  path=base/f'backup-v28-{stamp}.json'; path.write_text(json.dumps(backup,ensure_ascii=False,indent=2),encoding='utf-8')
  with sqlite3.connect(path.with_suffix('.sqlite3')) as dest: db.backup(dest)
  report('OK','Sauvegardes locales : '+path.name+' et .sqlite3')
  # Preserve assigned members when merging cosmetic duplicates; never transfer staff privileges.
  for n in order:
   r=selected[n]; desired=b['desired_permissions'](n); kw=dict(name=n,colour=discord.Colour(colors[n]),permissions=desired,reason='Rebirth V2.8')
   if r is None: r=await g.create_role(**kw); report('CORRIGÉ','Rôle créé : '+n)
   elif r.name!=n or r.colour.value!=colors[n] or r.permissions!=desired: r=await r.edit(**kw); report('CORRIGÉ','Rôle : '+n)
   selected[n]=r
   for dup in merges[n]:
    for m in members:
     if dup in m.roles and r not in m.roles: await m.add_roles(r,reason='Fusion cosmétique Rebirth')
    await dup.delete(reason='Doublon cosmétique Rebirth'); report('CORRIGÉ','Doublon supprimé : '+dup.name)
  for r in drops:
   await r.delete(reason='Ancienne région/langue Rebirth'); report('CORRIGÉ','Ancien rôle supprimé : '+r.name)
  # Discord can normalize positions. Verify actual fetched ordering; retry bulk only if necessary.
  for attempt in range(3):
   fresh={r.id:r for r in await g.fetch_roles()}; selected={n:fresh[r.id] for n,r in selected.items()}
   actual=sorted(order,key=lambda n:selected[n],reverse=True)
   if actual==order: break
   slots=sorted({r.position for r in selected.values()},reverse=True)
   if len(slots)!=len(order):
    # Distinct slots below bot (not touching the managed technical role).
    botpos=fresh[top.id].position
    if botpos<=len(order): raise RuntimeError('Pas assez de positions sous le rôle bot.')
    slots=list(range(botpos-1,botpos-1-len(order),-1))
   await g.edit_role_positions(positions={selected[n]:pos for n,pos in zip(order,slots)},reason='Hiérarchie Rebirth V2.8')
  fresh={r.id:r for r in await g.fetch_roles()}; selected={n:fresh[r.id] for n,r in selected.items()}
  actual=sorted(order,key=lambda n:selected[n],reverse=True)
  report('OK' if actual==order else 'ERREUR','Hiérarchie vérifiée : '+' > '.join(actual))
  for n,r in selected.items():
   report('OK' if r.name==n and r.colour.value==colors[n] and r.permissions==b['desired_permissions'](n) and sum(x.name==n for x in fresh.values() if not x.managed)==1 else 'ERREUR',f'{r.position} | {n} | #{r.colour.value:06X} | droits {r.permissions.value}')
  # Explicit role-based overwrites: public welcome, member areas, project test rooms, staff only.
  def access(): return discord.PermissionOverwrite(view_channel=True,read_message_history=True,send_messages=True,add_reactions=True,connect=True,speak=True,use_application_commands=True,create_public_threads=True,send_messages_in_threads=True)
  def overwrites(catname,cname=None,kind=None):
   public=catname==b['CAT_NAMES'][0]; private=catname==b['CAT_NAMES'][-1]; old=oldnames.get(cname,cname)
   ow={g.default_role:discord.PermissionOverwrite(view_channel=public,read_message_history=public,send_messages=False,add_reactions=False,connect=False,create_public_threads=False,create_private_threads=False,send_messages_in_threads=False,use_application_commands=False),me:discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True,add_reactions=True,embed_links=True,manage_channels=True,manage_messages=True)}
   if not private:
    for n in [member,veteran,*project]: ow[selected[n]]=access()
   for n in mod: ow[selected[n]]=access()
   if kind=='read':
    for r,o in ow.items():
     if r==me: continue
     o.send_messages=False; o.add_reactions=False; o.create_public_threads=False; o.create_private_threads=False; o.send_messages_in_threads=False
     if r in [selected[n] for n in admin] or (catname==b['CAT_NAMES'][5] and r in [selected[n] for n in b['ROADMAP']]): o.send_messages=True
   if old=='choisir-ses-roles':
    ow[g.default_role].view_channel=False
    for n in [member,veteran,*project,*mod]: ow[selected[n]].add_reactions=True
   if old in ('rapports-de-tests','beta-tests'):
    for n in [member,veteran]: ow[selected[n]]=discord.PermissionOverwrite(view_channel=False)
   return ow
  targets=[]
  for name,cat in cats.items(): targets.append((cat,overwrites(name),None,name))
  for catname,cname,kind,ch in plan: targets.append((ch,overwrites(catname,cname,kind),TOPICS.get(key(cname)) if kind!='voice' else None,cname))
  # Tickets are repaired only if their owner can be resolved unambiguously.
  members_by_id={m.id:m for m in members}
  for ch in channels:
   if isinstance(ch,discord.TextChannel) and ch.name.startswith('ticket-') and ch.name[7:].isdigit():
    owner=members_by_id.get(int(ch.name[7:]))
    if not owner or not any(isinstance(x,discord.Member) and x.id==owner.id for x in ch.overwrites): report('ERREUR','Ticket propriétaire non vérifiable : '+ch.name); continue
    ow={g.default_role:discord.PermissionOverwrite(view_channel=False),owner:discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True),me:discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True)}
    for n in mod: ow[selected[n]]=discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True)
    targets.append((ch,ow,None,ch.name))
  for ch,ow,topic,wanted_name in targets:
   # Category changes can affect synced children; fetch again before comparing.
   try:
    before=await g.fetch_channel(ch.id); kw={}
    if before.name!=wanted_name: kw['name']=wanted_name
    if signature(before.overwrites)!=signature(ow): kw['overwrites']=ow
    if topic is not None and before.topic!=topic: kw['topic']=topic
    if kw: await before.edit(**kw,reason='Rebirth V2.8'); report('CORRIGÉ',ch.name)
    after=await g.fetch_channel(ch.id)
    good=signature(after.overwrites)==signature(ow) and (topic is None or after.topic==topic) and after.name==wanted_name
    report('OK' if good else 'ERREUR','Permissions/description : '+ch.name)
   except discord.HTTPException as e: report('ERREUR',f'{ch.name} : {e}')
  # Exact existing panel markers, no duplicate posts. All mappings are shared with the permanent bot.
  byold={oldnames.get(cname,cname):ch for _,cname,_,ch in plan}
  async def marked(ch,marker):
   return [m async for m in ch.history(limit=None) if m.author.id==client.user.id and m.content==marker]
  async def panels():
   ch=byold.get('choisir-ses-roles')
   if ch is None: raise RuntimeError('Salon des rôles introuvable')
   for table,marker,mapping,title in [('reaction_panel','[WKC V3 roles]',b['REACTIONS'],'🎭 Choisis tes rôles'),('country_panel','[WKC V2.2 countries]',b['COUNTRY_REACTIONS'],'🌍 Choisis ta région')]:
    found=await marked(ch,marker)
    if len(found)>1: raise RuntimeError('Panneaux en double, IDs : '+str([m.id for m in found]))
    embed=discord.Embed(title=title,description='\n'.join(f'{e} — {n}' for e,n in mapping.items())+'\n\nRetire ta réaction pour retirer le rôle.',colour=0xD4AF37)
    if found:
     msg=found[0]
     if not msg.embeds or msg.embeds[0].to_dict()!=embed.to_dict(): await msg.edit(embed=embed,view=None)
    else: msg=await ch.send(marker,embed=embed)
    for reaction in msg.reactions:
     if str(reaction.emoji) not in mapping: await msg.clear_reaction(reaction.emoji)
    for emoji in mapping: await msg.add_reaction(emoji)
    msg=await ch.fetch_message(msg.id)
    db.execute(f'CREATE TABLE IF NOT EXISTS {table}(guild_id INTEGER PRIMARY KEY,channel_id INTEGER,message_id INTEGER)')
    db.execute(f'INSERT OR REPLACE INTO {table}(guild_id,channel_id,message_id) VALUES(?,?,?)',(g.id,ch.id,msg.id)); db.commit()
    good={str(r.emoji) for r in msg.reactions if r.me}==set(mapping)
    report('OK' if good else 'ERREUR','Panneau '+title+' — '+str(msg.id))
    # Existing reactions: reapply only valid cosmetic roles for validated members; do not strip manual assignments.
    for reaction in msg.reactions:
     n=mapping.get(str(reaction.emoji))
     if not n: continue
     async for user in reaction.users(limit=None):
      m=members_by_id.get(user.id)
      if not m or m.bot or not (any(r.name in [member,veteran,*project,*mod] for r in m.roles) or m.guild_permissions.manage_guild): continue
      if selected[n] not in m.roles:
       try: await m.add_roles(selected[n],reason='Réaction existante Rebirth'); report('CORRIGÉ',f'Réaction {reaction.emoji} → {n}, membre {m.id}')
       except discord.HTTPException as e: report('ERREUR',f'Réaction membre {m.id} : {e}')
   for msg in await marked(ch,'[WKC V2 roles]'):
    if msg.components: await msg.edit(view=None,embed=discord.Embed(title='Ancien panneau : utilise les réactions ci-dessus.'))
  try: await panels()
  except (RuntimeError,discord.HTTPException,sqlite3.Error) as e: report('ERREUR',str(e))
  try:
   ch=byold['reglement-rules']; target=None
   if ch.id!=RULES_ID:
    try: target=await ch.fetch_message(RULES_ID)
    except discord.NotFound: pass
   if target is None:
    found=await marked(ch,'[WKC V2 rules]')
    if len(found)!=1: raise RuntimeError('Message règlement introuvable/ambigu ; vérifier son ID.')
    target=found[0]; report('INFO',f'Règlement retrouvé par marqueur : {target.id}')
   if target.author.id!=client.user.id: raise RuntimeError('Le bot ne possède pas le message règlement')
   await target.edit(embed=discord.Embed(title='📜 Règlement officiel de la communauté Rebirth',description=RULES,colour=0xD4AF37),view=b['Welcome']())
   checked=await ch.fetch_message(target.id)
   good=bool(checked.embeds and checked.embeds[0].description==RULES and any(getattr(x,'custom_id',None)=='wkc:v2:accept' for row in checked.components for x in row.children))
   report('OK' if good else 'ERREUR','Règlement et bouton : '+str(target.id))
  except (KeyError,RuntimeError,discord.HTTPException) as e: report('ERREUR',f'Règlement : {e}')
  try:
   ch=byold['🎫・ouvrir-un-ticket']; found=await marked(ch,'[WKC V2 ticket]')
   if len(found)>1: raise RuntimeError('Panneaux tickets multiples')
   if found: msg=await found[0].edit(view=b['Ticket']())
   else: msg=await ch.send('[WKC V2 ticket]',embed=discord.Embed(title='🆘 Assistance privée',colour=0xD4AF37),view=b['Ticket']())
   msg=await ch.fetch_message(msg.id)
   good=any(getattr(x,'custom_id',None)=='wkc:v2:ticket' for row in msg.components for x in row.children)
   report('OK' if good else 'ERREUR','Bouton ticket : '+str(msg.id))
  except (KeyError,RuntimeError,discord.HTTPException) as e: report('ERREUR',f'Ticket : {e}')
  for m in members:
   if m.bot: continue
   if any(r.name in [member,veteran,*project,*mod] for r in m.roles) or m.guild_permissions.manage_guild: continue
   if selected[entry] not in m.roles:
    try: await m.add_roles(selected[entry],reason='Accueil Rebirth'); report('CORRIGÉ',f'Rôle entrée : {m.id}')
    except discord.HTTPException as e: report('ERREUR',f'Accueil {m.id} : {e}')
  report('INFO','Test interactif réel après redémarrage nécessaire : arrivée, règlement, ajout/retrait de réaction, création de ticket.')
  if errors: raise RuntimeError(f'{len(errors)} anomalie(s) détectée(s) ; lire le rapport.')
  report('OK','Contrôles structurels terminés ; tests interactifs non exécutés.')
 except Exception as e:
  report('ERREUR',str(e)); raise
 finally:
  save(); print('Rapport :',f'rapport-v28-{stamp}.json',flush=True)
