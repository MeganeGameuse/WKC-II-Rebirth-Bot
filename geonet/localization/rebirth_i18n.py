"""Editorial FR/US/JP localization. Never translates or writes member data.
Explicit call-site adapters, no patch of discord.py or permission checks.
"""
from pathlib import Path
import re
from copy import deepcopy
from uuid import uuid4
import discord
from discord import app_commands
from geonet.localization.rebirth_langues_data import preferred

CAT = {}
for line in Path(__file__).with_name('rebirth_i18n_catalog.tsv').read_text(encoding='utf-8').splitlines():
    fr,en,jp = (s.replace(r'\n','\n') for s in line.split('\t'))
    if fr in CAT and CAT[fr] != (en,jp): raise ValueError(f'Duplicate translation: {fr}')
    CAT[fr]=(en,jp)
BASE=None


def configure(base):
    global BASE
    BASE=base


def language(member, locale=''):
    if BASE is None or member is None: return 'FR'
    return preferred(BASE.db, member.id, [r.id for r in getattr(member,'roles',())], locale)


def tr(s, lang):
    if not isinstance(s,str) or lang not in ('US','JP'): return s
    pair=CAT.get(s)
    return pair[lang=='JP'] if pair else s


def fixed(s, lang):
    """Only known bot text, never arbitrary substring translation."""
    if not isinstance(s,str) or lang=='FR': return s
    if s in CAT: return tr(s,lang)
    # Explicit templates: preserve the captured URL, mention, date or number.
    patterns=(
        (r'GR minimum requis : (\d+)\.', 'Minimum GR required: {}.', '必要な最低GR：{}。'),
        (r'Limite de (\d+) builds atteinte\.', 'Limit of {} builds reached.', 'ビルド上限（{}件）に達しました。'),
        (r'Publié : (https://[^\s]+)', 'Published: {}', '投稿しました：{}'),
        (r'⚔️ Expédition publiée : (https://[^\s]+)', '⚔️ Expedition published: {}','⚔️ 遠征を投稿しました：{}'),
        (r'Ticket créé : (<#\d+>)', 'Ticket created: {}','チケットを作成しました：{}'),
        (r'Un ticket existe déjà : (<#\d+>)','A ticket already exists: {}','チケットは作成済みです：{}'),
        (r'Choisis tes rôles par réaction : (.+)','Choose your roles by reaction: {}','リアクションでロールを選んでください：{}'),
        (r'Tableau disponible : (https://[^\s]+)\nTu peux l’épingler manuellement\.', 'Board available: {}\nYou can pin it manually.','掲示板：{}\n手動でピン留めできます。'),
    )
    for pat,en,jp in patterns:
        m=re.fullmatch(pat,s)
        if m: return (jp if lang=='JP' else en).format(*m.groups())
    return s


# Explicit field types. User-authored gear, strategy, bios, names, notes, etc. stay untouched.
SYSTEM_VALUES={
 '🔒 Confidentialité','🌍 Région','🤝 Entraide','📅 Départ','🕒 Départ','🔔 Notification multi','🔔 Notification',
 'Aventuriers inscrits','🎮 Version déclarée requise','📜 Expéditions ouvertes','Aucun résultat','Aucune expédition accessible',
 '👤 Personnage','⚔️ Aventures','🗡️ Mes builds','🏆 Mes distinctions','⚙️ Préférences','📜 Registre royal','⚔️ Tableau des quêtes','🔥 Rebirth','Avancement','ℹ️ Calcul',
 'Guide','✍️ Auteur',
}
GUIDE_FIELDS={'👤 Personnage et navigation','⚔️ Expéditions GeoNet','🗡️ Bibliothèque de builds','🏰 Communauté et projet','✉️ Guide et notifications','Autres commandes','📖 Encyclopédie royale','💎 Soutien Rebirth','🆕 Nouvelles commandes','🔧 Commandes modifiées'}


def badge_line(s,lang):
    # Translate only a known award name in the exact generated format; reason stays opaque.
    m=re.match(r'^(\S+ )(?:(\*\*)([^*]+)\*\*|([^—]+?))(?:( — .*)|$)',s)
    if not m: return s
    prefix,stars,bold,plain,tail=m.groups()
    name=bold if stars else plain
    if name not in CAT: return s
    return prefix+('**'+tr(name,lang)+'**' if stars else tr(name,lang))+(tail or '')


def embed_copy(embed,lang):
    if lang=='FR' or embed is None: return embed
    d=deepcopy(embed.to_dict())
    title=d.get('title','')
    desc=d.get('description') or ''
    # Generated profile, build and expedition titles begin with an emoji; they are not translated by substring.
    if title in CAT and not desc.startswith('Build #') and not d.get('footer',{}).get('text','').startswith('⚜️ GeoNet • Session #'): d['title']=tr(title,lang)
    if desc in CAT: d['description']=tr(desc,lang)
    elif title=='📜 Règlement officiel de la communauté Rebirth':
        from geonet.localization.rebirth_i18n_rules import matches_rules,RULE_TRANSLATIONS
        if matches_rules(desc): d['description']=RULE_TRANSLATIONS[lang]
    elif title in ('🎭 Choisis tes rôles','🌍 Choisis ton pays'):
        lines=[]
        for line in desc.split('\n'):
            if ' — ' in line:
                a,b=line.split(' — ',1); line=a+' — '+tr(b,lang)
            else: line=tr(line,lang)
            lines.append(line)
        d['description']='\n'.join(lines)
    elif title=='⚜️ Bienvenue à Balandor !':
        m=re.match(r'^(<@!?\d+>), tu viens de rejoindre ',desc)
        if m:
            from geonet.localization.rebirth_i18n_welcome import WELCOME
            d['description']=WELCOME[lang].format(member=m[1])
    elif title=='⚔️ Centre multijoueur GeoNet':
        d['description']='\n'.join(tr(chunk,lang) for chunk in (desc.rsplit('\n',1) if desc.endswith('autres annonces.') else [desc]))
    elif title=='🔎 Registre des aventuriers':
        m=re.fullmatch(r'Plateforme : \*\*(.*?)\*\* • Région : \*\*(.*?)\*\* • GR ≥ (\d+)',desc)
        if m: d['description']=(f'Platform: **{tr(m[1],lang)}** • Region: **{tr(m[2],lang)}** • GR ≥ {m[3]}' if lang=='US' else f'プラットフォーム：**{tr(m[1],lang)}** • 地域：**{tr(m[2],lang)}** • GR ≥ {m[3]}')
    elif title=='⚔️ Confirme ton expédition':
        a,sep,b=desc.rpartition('\n')
        if sep: d['description']=a+sep+tr(b,lang)
    elif re.fullmatch(r'Build #\d+ • .+',desc):
        a,b=desc.split(' • ',1); d['description']=a+' • '+tr(b,lang)
    elif re.fullmatch(r'\d+ build\(s\) • Page \d+/\d+(?:\nFiltre : .*)?',desc,re.S):
        m=re.fullmatch(r'(\d+) build\(s\) • Page (\d+/\d+)(?:\nFiltre : (.*))?',desc,re.S)
        d['description']=(f'{m[1]} build(s) • Page {m[2]}' if lang=='US' else f'{m[1]} 件 • ページ {m[2]}')+((('\nFilter: ' if lang=='US' else '\n絞り込み：')+m[3]) if m[3] else '')
    elif title=='🔔 Ton expédition approche':
        m=re.fullmatch(r'Session #(\d+) — départ (<t:\d+:R>) \( (<t:\d+:F>) \)\.\nRetrouve ton annonce dans (<#\d+>)\.',desc)
        if m: d['description']=(f'Session #{m[1]} — departure {m[2]} ({m[3]}).\nFind your announcement in {m[4]}.' if lang=='US' else f'遠征 #{m[1]} — 出発 {m[2]}（{m[3]}）。\n募集投稿：{m[4]}。')
    elif title=='🏆 Registre royal des distinctions':
        m=re.fullmatch(r'(\*\*.*\*\*) • (\d+) distinction\(s\) visible\(s\)\.',desc,re.S)
        if m: d['description']=m[1]+(f' • {m[2]} visible achievement(s).' if lang=='US' else f' • 表示可能な称号 {m[2]} 件。')
    for f in d.get('fields',[]):
        name=f['name']; val=f['value']; f['name']=tr(name,lang)
        if name in SYSTEM_VALUES or name=='Résultats (20 maximum)': f['value']=tr(val,lang)
        if title=='🔥 Projet Rebirth' and val.startswith('**') and '**\n' in val:
            state,proof=val[2:].split('**\n',1)
            f['value']='**'+tr(state,lang)+'**\n'+proof
        if name in GUIDE_FIELDS:
            val=tr(val,lang)
            lines=[]
            for line in val.split('\n'):
                m=re.fullmatch(r'(\*\*/[a-z_]+\*\* — )(.*)',line)
                lines.append(m[1]+tr(m[2],lang) if m else line)
            f['value']='\n'.join(lines)[:1024]
        if name in ('🏆 Distinctions communautaires','🎖️ Récompenses obtenues','📜 Motifs du staff (privés)'):
            f['value']='\n'.join(tr(badge_line(line,lang),lang) for line in val.split('\n'))
        if title=='🏆 Registre royal des distinctions' and ' ' in name:
            em,award=name.split(' ',1)
            if award in CAT:
                f['name']=em+' '+tr(award,lang)
                if ' • ' in val: f['value']=' • '.join(tr(p,lang) for p in val.split(' • '))
                else: f['value']='\n'.join(tr(p,lang) for p in val.split('\n'))
        if title=='⚔️ Centre multijoueur GeoNet':
            m=re.fullmatch(r'(\S+) (.+) \((\d+)\)',name)
            if m and m[2] in CAT:
                f['name']=f'{m[1]} {tr(m[2],lang)} ({m[3]})'
                f['value']=tr(val,lang).replace(' · jusqu’à <t:', ' · until <t:' if lang=='US' else ' · 終了 <t:')
            if name.startswith('⚔️ #'):
                lines=val.split('\n')
                if lines:
                    p,sep,status=lines[0].rpartition(' · ')
                    if sep: lines[0]=p+sep+tr(status,lang)
                if len(lines)>1: lines[1]=tr(lines[1],lang)
                if len(lines)>2 and lines[2].startswith('Version : '): lines[2]=tr('Version',lang)+': '+lines[2][10:]
                if len(lines)>3 and lines[3].startswith('[Ouvrir l’annonce]('): lines[3]='['+tr('Ouvrir l’annonce',lang)+']('+lines[3].split('](',1)[1]
                f['value']='\n'.join(lines)
    if 'footer' in d and 'text' in d['footer']: d['footer']['text']=tr(d['footer']['text'],lang)
    # Discord limits: do not deliver an invalid embed if translation expands the original.
    candidate=discord.Embed.from_dict(d)
    if len(candidate)>6000 or any(len(f.name)>256 or len(f.value)>1024 for f in candidate.fields) or len(candidate.description or '')>4096 or len(candidate.title or '')>256:
        return embed
    return candidate


def view_in_language(view,lang):
    if view is None or lang=='FR': return view
    # These are fresh or user-bound view instances; never call on a shared public view.
    for item in view.children:
        if hasattr(item,'label') and item.label: item.label=tr(item.label,lang)[:80]
        if hasattr(item,'placeholder') and item.placeholder: item.placeholder=tr(item.placeholder,lang)[:150]
        for opt in getattr(item,'options',[]):
            # Keep internal option value (e.g. "Toutes") unchanged.
            opt.label=tr(opt.label,lang)[:100]
    return view


def payload(kwargs,lang):
    kwargs=dict(kwargs)
    if 'content' in kwargs: kwargs['content']=fixed(kwargs['content'],lang)
    if 'embed' in kwargs: kwargs['embed']=embed_copy(kwargs['embed'],lang)
    if 'embeds' in kwargs and kwargs['embeds'] is not None: kwargs['embeds']=[embed_copy(e,lang) for e in kwargs['embeds']]
    if 'view' in kwargs: kwargs['view']=view_in_language(kwargs['view'],lang)
    return kwargs


def private_controls(i, source, result, *, editing=False):
    # Only for private embeds, not files/exports, errors or deliberately closed views.
    if not (source.get('embed') or source.get('embeds')) or source.get('file') or source.get('files'):
        return result
    if editing and ('view' not in source or source['view'] is None): return result
    view=result.get('view') or discord.ui.View(timeout=300)
    for child in list(view.children):
        if (getattr(child,'custom_id',None) or '').startswith('wkc:private:'):
            view.remove_item(child)
    # Do not displace functional controls or expand beyond Discord's 5 rows.
    if any(getattr(c,'row',None)==4 or getattr(c,'_rendered_row',None)==4 for c in view.children): return result
    uid=i.user.id
    original=tuple(deepcopy(e.to_dict()) for e in ([source['embed']] if source.get('embed') else source['embeds']))
    added=[]
    try:
        for code,emoji,label in FLAGS:
            b=discord.ui.Button(label=label,emoji=emoji,row=4,style=discord.ButtonStyle.secondary,custom_id=f'wkc:private:{uuid4().hex}:{code}')
            async def callback(j,code=code):
                if j.user.id!=uid or not j.message or not j.message.flags.ephemeral:
                    return await j.response.send_message('Access denied / アクセス不可',ephemeral=True)
                lang=language(j.user,getattr(j,'locale','')) if code=='auto' else code
                embeds=[embed_copy(discord.Embed.from_dict(deepcopy(e)),lang) for e in original]
                note={'FR':'Les actions restent sur le panneau précédent.','US':'Use the controls on the previous panel.','JP':'操作は元の画面から行ってください。'}[lang]
                await j.response.send_message(content=note,embeds=embeds,ephemeral=True,allowed_mentions=discord.AllowedMentions.none())
            b.callback=callback; view.add_item(b); added.append(b)
    except (ValueError,TypeError):
        for b in added: view.remove_item(b)
        return result
    result['view']=view
    return result


async def send(i,*args,**kw):
    lang=language(i.user,getattr(i,'locale','')) if kw.get('ephemeral') else 'FR'
    if args: args=(fixed(args[0],lang),*args[1:])
    result=payload(kw,lang)
    if kw.get('ephemeral'): result=private_controls(i,kw,result)
    return await i.response.send_message(*args,**result)


async def followup(i,*args,**kw):
    lang=language(i.user,getattr(i,'locale','')) if kw.get('ephemeral') else 'FR'
    if args: args=(fixed(args[0],lang),*args[1:])
    result=payload(kw,lang)
    if kw.get('ephemeral'): result=private_controls(i,kw,result)
    return await i.followup.send(*args,**result)


async def edit(i,**kw):
    private=bool(i.message and i.message.flags.ephemeral)
    lang=language(i.user,getattr(i,'locale','')) if private else 'FR'
    result=payload(kw,lang)
    if private: result=private_controls(i,kw,result,editing=True)
    return await i.response.edit_message(**result)


async def modal(i,form):
    lang=language(i.user,getattr(i,'locale',''))
    form.title=tr(form.title,lang)[:45]
    for field in form.children:
        if getattr(field,'label',None): field.label=tr(field.label,lang)[:45]
        if getattr(field,'placeholder',None): field.placeholder=tr(field.placeholder,lang)[:100]
    return await i.response.send_modal(form)


async def dm(member,*args,**kw):
    lang=language(member)
    if args: args=(fixed(args[0],lang),*args[1:])
    return await member.send(*args,**payload(kw,lang))


PUBLIC_FACTORIES={}
FLAGS=(('auto','🌐','Ma langue'),('FR','🇫🇷','FR'),('US','🇺🇸','EN'),('JP','🇯🇵','日本語'))


def add_public_buttons(base,view,kind):
    """Add four buttons on an unused row; retain original action IDs/callbacks."""
    for code,emoji,label in FLAGS:
        b=discord.ui.Button(label=label,emoji=emoji,style=discord.ButtonStyle.secondary,row=4,custom_id=f'wkc:i18n:{kind}:{code}')
        async def callback(i,code=code):
            if i.guild_id!=base.GID or not i.message or not base.client.user or i.message.author.id!=base.client.user.id:
                return await i.response.send_message('Publication Rebirth non reconnue.',ephemeral=True)
            if not i.channel or not hasattr(i.channel,'permissions_for') or not i.channel.permissions_for(i.user).view_channel:
                return await i.response.send_message('Access denied / アクセス不可',ephemeral=True)
            lang=language(i.user,getattr(i,'locale','')) if code=='auto' else code
            if kind=='rules' and lang!='FR':
                from geonet.localization.rebirth_i18n_rules import matches_rules
                if len(i.message.embeds)!=1 or not matches_rules(i.message.embeds[0].description):
                    return await i.response.send_message('Rules have changed; editorial translation required. / ルールが変更されました。翻訳の更新が必要です。',ephemeral=True)
            if not i.message.embeds: return await i.response.send_message('Translation unavailable / 翻訳は利用できません。',ephemeral=True)
            note={'FR':'Les actions restent sur le post original.','US':'Use the controls on the original post.','JP':'操作は元の投稿から行ってください。'}[lang]
            await i.response.send_message(content=note,embeds=[embed_copy(e,lang) for e in i.message.embeds],ephemeral=True,allowed_mentions=discord.AllowedMentions.none())
        b.callback=callback; view.add_item(b)
    return view


def register_public(kind,factory):
    PUBLIC_FACTORIES[kind]=factory


def install_retrofit(base):
    @base.tree.command(name='actualiser_langues',description='Admin : ajouter les langues à un panneau dynamique existant')
    @app_commands.default_permissions(administrator=True)
    async def actualiser(i:discord.Interaction,message_id:str):
        if i.guild_id!=base.GID or not i.user.guild_permissions.administrator or not message_id.isdigit() or len(message_id)>20 or not 0<int(message_id)<2**64 or not isinstance(i.channel,(discord.TextChannel,discord.Thread)):
            return await send(i,'Commande réservée aux administrateurs dans le salon du message.',ephemeral=True)
        await i.response.defer(ephemeral=True)
        try: msg=await i.channel.fetch_message(int(message_id))
        except discord.HTTPException: return await followup(i,'Message introuvable.',ephemeral=True)
        if msg.author.id!=base.client.user.id: return await followup(i,'Message non publié par GeoNetCompanion.',ephemeral=True)
        ids={getattr(c,'custom_id',None) for row in msg.components for c in row.children}
        # Never replace unknown buttons or URL links; only exact known component set.
        for kind,factory in PUBLIC_FACTORIES.items():
            view=factory(); full={c.custom_id for c in view.children}
            old={x for x in full if not x.startswith('wkc:i18n:')}
            if ids==full: return await followup(i,'Langues déjà présentes.',ephemeral=True)
            if ids==old:
                if kind=='session':
                    row=base.db.execute('SELECT s.closed FROM v3_session_messages m JOIN sessions s ON s.id=m.session_id WHERE m.message_id=? AND m.channel_id=?',(msg.id,msg.channel.id)).fetchone()
                    if not row or row[0]: continue
                if not old:
                    if kind=='roles' and msg.content not in ('[WKC V3 roles]','[WKC V2.2 countries]'): continue
                    elif kind=='closed':
                        row=base.db.execute('SELECT s.closed FROM v3_session_messages m JOIN sessions s ON s.id=m.session_id WHERE m.message_id=? AND m.channel_id=?',(msg.id,msg.channel.id)).fetchone()
                        if not row or not row[0]: continue
                    elif kind not in ('roles','closed'): continue
                # Preserve disabled action controls on the source message.
                old_components={getattr(c,'custom_id',None):c for row in msg.components for c in row.children}
                for item in view.children:
                    prior=old_components.get(item.custom_id)
                    if prior is not None and hasattr(prior,'disabled'): item.disabled=prior.disabled
                # Guard against arbitrary messages, use only the source view with matching component IDs.
                try: await msg.edit(view=view)
                except discord.HTTPException: return await followup(i,'Discord a refusé la mise à jour.',ephemeral=True)
                return await followup(i,'Boutons de langue ajoutés. Message et commentaires conservés.',ephemeral=True)
        await followup(i,'Interface non reconnue. Aucune modification. Pour un post statique, utilise /traductions_post.',ephemeral=True)


def install_legacy_views(base):
    """Keep the original accept/ticket callbacks, add translation controls only."""
    def rules(): return add_public_buttons(base,base.Welcome(),'rules')
    def ticket(): return add_public_buttons(base,base.Ticket(),'ticket')
    def roles(): return add_public_buttons(base,discord.ui.View(timeout=None),'roles')
    def welcome(): return add_public_buttons(base,discord.ui.View(timeout=None),'welcome')
    for key,factory in (('rules',rules),('ticket',ticket),('roles',roles),('welcome',welcome)):
        base.client.add_view(factory())
        if key!='welcome': register_public(key,factory)
