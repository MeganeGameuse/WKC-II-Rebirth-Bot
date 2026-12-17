"""Opt-in community support. Only administrator-confirmed payments enter the ledger."""
import asyncio
import logging
import os
import discord
from discord import app_commands
from geonet.localization.rebirth_langues import language_for
import geonet.support.rebirth_dons_data as d

LOG=logging.getLogger(__name__)
CATEGORY=1580334523806384199
ROLE='💎 Donateur Rebirth'
CHANNEL='💎・soutenir-rebirth'
MARK='⚜️ WHITE KNIGHT CHRONICLE REBIRTH • Soutien / Support / 支援'
COPY={
'FR':{
 'title':'💎 Soutenir le projet White Knight Chronicle Rebirth','goal':'Objectif mensuel','net':'Montant net confirmé','gross':'Participations brutes','fees':'Frais PayPal','refunds':'Remboursements','count':'Paiements confirmés','left':'Reste à financer','past':'Bilan du mois précédent','mode':'Validation manuelle des paiements PayPal par le responsable ; compteur mis à jour automatiquement.','purpose':'**Notre ambition**\nOptimiser en profondeur le gameplay, l’aggro, le poids des équipements et le farm, puis proposer une version japonaise 1.15 optimisée et traduite à 100 % en français, avec son contenu plus poussé. Développer une encyclopédie interactive issue des données du jeu, réunir une communauté internationale et enrichir GeoNetCompanion.\n\n**⏳ Un investissement avant tout humain**\nChaque correctif représente des heures de temps personnel : recherches, rétro-ingénierie, programmation, traduction et tests. Votre participation soutient en premier lieu ce temps de travail.\n\n**Votre soutien contribue également à :**\n☁️ Hébergement de GeoNetCompanion\n🤖 Abonnement mensuel ChatGPT Plus utilisé pour le projet\n⚙️ Crédits et jetons supplémentaires Codex\n💾 Ressources techniques, stockage et sauvegardes\n\n**Participation libre et facultative.** Aucun minimum imposé, aucun abonnement obligatoire, aucun avantage en jeu. Les guides et fonctionnalités communautaires restent gratuits. Projet indépendant porté par Meganegameuse ; ce soutien n’est pas présenté comme un don caritatif. Merci pour votre présence, votre entraide et votre passion.','pay':'Soutenir via PayPal','unconfigured':'Lien PayPal non configuré. Aucun paiement demandé pour le moment.','how':'Choisis librement ton montant sur PayPal. Pour associer un paiement à ton compte Discord, contacte le responsable en privé avec sa référence. Ne publie aucune information bancaire. Le responsable vérifiera le paiement dans PayPal.','mine':'Mes participations','empty':'Aucune participation enregistrée.','badge':'Bienfaiteur de Rebirth','public':'Reconnaissance publique activée.','private':'Participation privée ; aucun rôle ni distinction publique.','show':'Afficher ma reconnaissance','hide':'Rester anonyme','history':'Bilans mensuels','thanks':'Merci pour ton soutien au projet White Knight Chronicle Rebirth ! Ta participation a été confirmée. /mes_dons permet de consulter ton historique et de choisir si tu souhaites afficher ta reconnaissance.','reversed':'annulé / remboursé intégralement','status':'Statut','noaccess':'Accès refusé.','noeligible':'Aucune participation nette éligible.','roleerror':'Le registre est enregistré ; rôle à resynchroniser par le responsable.','credit':'Net','balance':'Montant net du mois','history_note':'Bilans des participations, pas des dépenses. Les remboursements sont déduits à leur date réelle.','private_note':'Le rôle révèle votre participation aux autres membres. Aucun montant ni nom de payeur n’est publié.'},
'US':{
 'title':'💎 Support the White Knight Chronicle Rebirth project','goal':'Monthly goal','net':'Confirmed net amount','gross':'Gross contributions','fees':'PayPal fees','refunds':'Refunds','count':'Confirmed payments','left':'Remaining goal','past':'Previous month summary','mode':'PayPal payments are manually verified by the project lead; the counter updates automatically.','purpose':'**Our ambition**\nImprove gameplay, aggro, equipment weight and farming in depth, then deliver an optimized Japanese 1.15 edition with its richer content fully translated into French. Build an interactive encyclopedia using game data, unite an international community and improve GeoNetCompanion.\n\n**⏳ A commitment of personal time**\nEvery fix involves hours of research, reverse engineering, programming, translation and testing. Your contribution primarily supports that personal time.\n\n**Your support also contributes to:**\n☁️ GeoNetCompanion hosting\n🤖 Monthly ChatGPT Plus subscription used for the project\n⚙️ Additional Codex credits and tokens\n💾 Technical resources, storage and backups\n\n**Voluntary support.** No minimum, mandatory subscription or gameplay advantage. Community guides and features remain free. An independent project led by Meganegameuse; this is not presented as a charitable donation. Thank you for your presence, help and passion.','pay':'Support via PayPal','unconfigured':'PayPal link not configured. No payment requested yet.','how':'Choose your amount on PayPal. To associate a payment with your Discord account, privately contact the project lead with its reference. Do not post banking details. The lead will verify the payment in PayPal.','mine':'My contributions','empty':'No contributions recorded.','badge':'Benefactor of Rebirth','public':'Public recognition enabled.','private':'Private support; no public role or achievement.','show':'Show my recognition','hide':'Remain anonymous','history':'Monthly summaries','thanks':'Thank you for supporting White Knight Chronicle Rebirth! Your contribution was confirmed. Use /mes_dons to see your history and choose whether to display your recognition.','reversed':'cancelled / fully refunded','status':'Status','noaccess':'Access denied.','noeligible':'No eligible net contribution.','roleerror':'Ledger saved; the administrator needs to resync the role.','credit':'Net','balance':'Monthly net amount','history_note':'Contribution summaries, not spending reports. Refunds are deducted on their actual date.','private_note':'The role reveals your support to other members. No payer name or amount is published.'},
'JP':{
 'title':'💎 White Knight Chronicle Rebirth プロジェクトを支援','goal':'月間目標','net':'確認済み純受取額','gross':'支援総額','fees':'PayPal手数料','refunds':'返金','count':'確認済み支払い件数','left':'目標までの残額','past':'前月の集計','mode':'責任者がPayPalの支払いを手動で確認し、カウンターは自動更新されます。','purpose':'**私たちの目標**\nゲームプレイ、敵のヘイト、装備重量、素材収集を改善し、より豊富な内容を持つ日本版1.15を最適化して、完全なフランス語翻訳を実現することです。ゲームデータに基づく百科事典、国際コミュニティ、GeoNetCompanionの機能も発展させます。\n\n**⏳ 最も大切なものは作業時間**\n調査、解析、プログラミング、翻訳、テストには多くの個人の時間が必要です。ご支援はまずこの作業時間を支えます。\n\n**その他の支援用途**\n☁️ GeoNetCompanionのホスティング\n🤖 プロジェクトで使用するChatGPT Plusの月額費用\n⚙️ Codexの追加クレジット・トークン\n💾 技術リソース、ストレージ、バックアップ\n\n**支援は任意です。** 最低金額、継続課金、ゲーム内特典はありません。コミュニティ機能とガイドは無料です。Meganegameuseによる独立プロジェクトであり、慈善寄付としての募集ではありません。皆様の参加とご協力に感謝します。','pay':'PayPalで支援','unconfigured':'PayPalリンクは未設定です。現在は支払いを求めていません。','how':'PayPalで金額を自由に選択してください。Discordアカウントと関連付ける場合は責任者に取引IDを非公開で連絡してください。銀行情報を投稿しないでください。責任者がPayPalで確認します。','mine':'支援履歴','empty':'登録された支援はありません。','badge':'Rebirthの支援者','public':'支援者表示を有効にしました。','private':'非公開設定：公開ロール・称号なし。','show':'支援者表示を有効にする','hide':'匿名にする','history':'月別集計','thanks':'White Knight Chronicle Rebirthへのご支援ありがとうございます。支払いを確認しました。/mes_dons で履歴と公開設定を確認できます。','reversed':'取消・全額返金','status':'状態','noaccess':'アクセスできません。','noeligible':'対象となる純支援額がありません。','roleerror':'記録は保存済みです。管理者によるロール再同期が必要です。','credit':'純額','balance':'月間純受取額','history_note':'支援額の集計であり支出報告ではありません。返金は実際の返金日に計上します。','private_note':'ロールにより支援者であることが他のメンバーに表示されます。氏名や金額は公開しません。'}}

def t(lang):return COPY.get(lang,COPY['FR'])
def eur(n):return f'{n/100:.2f} €'
def previous(m):
    y,k=map(int,m.split('-')); return f'{y-1 if k==1 else y:04d}-{12 if k==1 else k-1:02d}'
def line(s,lang):
    a=t(lang);return f"{a['gross']}: {eur(s['gross'])}\n{a['fees']}: {eur(s['fee'])}\n{a['refunds']}: {eur(s['refund'])}\n{a['net']}: **{eur(s['net'])}** / {eur(s['goal'])}\n{a['count']}: {s['count']}"
def panel(db,gid,lang,link):
    a=t(lang);m=d.month();s=d.totals(db,gid,m);pct=s['net']*100//s['goal'];filled=max(0,min(10,pct//10))
    e=discord.Embed(title=a['title'],description=a['purpose'],colour=0xD4AF37)
    e.add_field(name=f"{a['goal']} — {m}",value=f"**{eur(s['net'])} / {eur(s['goal'])}**\n"+'🟨'*filled+'⬛'*(10-filled)+f' {pct}%\n'+line(s,lang)+f"\n{a['left']}: {eur(max(0,s['goal']-s['net']))}",inline=False)
    old=previous(m);e.add_field(name=f"{a['past']} — {old}",value=line(d.totals(db,gid,old),lang),inline=False)
    e.add_field(name='ℹ️',value=a['mode']+'\n'+(a['how'] if link else a['unconfigured'])+'\n'+a['history_note'],inline=False)
    e.set_footer(text=MARK);return e

def history_embed(db,gid,lang):
    a=t(lang); e=discord.Embed(title=a['history'],description=a['history_note'],colour=0xD4AF37)
    m=d.month()
    for _ in range(12):
        e.add_field(name=m,value=line(d.totals(db,gid,m),lang),inline=False);m=previous(m)
    return e

def personal(db,gid,uid,lang):
    a=t(lang); rows=d.history(db,gid,uid)
    e=discord.Embed(title=a['mine'],description='\n'.join(f'{dt} — {eur(gross)} ({a["credit"]}: {eur(gross-fee)})'+(' — '+a['reversed'] if rev else '') for dt,gross,fee,rev in rows) or a['empty'],colour=0xD4AF37)
    refunds=db.execute('''SELECT r.paid,r.debit FROM rebirth_don_refunds r JOIN rebirth_don_payments p ON p.gid=r.gid AND p.ref=r.payment WHERE p.gid=? AND p.uid=? ORDER BY r.paid DESC LIMIT 20''',(gid,uid)).fetchall()
    if refunds:e.add_field(name=a['refunds'],value='\n'.join(f'{dt} — {eur(n)}' for dt,n in refunds),inline=False)
    e.add_field(name=a['status'],value=(a['public'] if d.visible(db,gid,uid) else a['private'])+'\n'+a['private_note'],inline=False)
    return e

def install(base):
    db,tree,client=base.db,base.tree,base.client;gid=base.GID;d.migrate(db);lock=asyncio.Lock();last=None
    try: link=d.paypal_url(os.getenv('REBIRTH_PAYPAL_ME',''))
    except ValueError: LOG.warning('REBIRTH_PAYPAL_ME invalide : paiement désactivé');link=''
    def lang(i): return language_for(base,i)
    async def answer(i,text=None,**kw):
        fn=i.followup.send if i.response.is_done() else i.response.send_message
        await fn(content=text,ephemeral=True,allowed_mentions=discord.AllowedMentions.none(),**kw)
    async def allowed(i,admin=False):
        if i.guild_id!=gid or not isinstance(i.user,discord.Member) or (admin and not (i.user.id==i.guild.owner_id or i.user.guild_permissions.administrator)):
            await answer(i,'Accès refusé / Access denied / アクセス不可');return False
        return await tree.interaction_check(i)
    def safe_role(g):
        rid,_,_=d.config(db,gid);r=g.get_role(rid) if rid else None
        if not r or r.name!=ROLE or r.managed or r.permissions.value or r>=g.me.top_role: raise RuntimeError('Rôle Donateur non reconnu ou non sûr.')
        return r
    async def sync_member(g,member):
        r=safe_role(g);should=d.public_badge(db,gid,member.id) and not member.bot
        if should and r not in member.roles:await member.add_roles(r,reason='Rebirth : participation vérifiée et visibilité autorisée')
        elif not should and r in member.roles:await member.remove_roles(r,reason='Rebirth : confidentialité ou absence de participation nette')
    def view(locale='FR',public=False):
        v=discord.ui.View(timeout=None if public else 900)
        a=t(locale)
        if link:v.add_item(discord.ui.Button(label=a['pay'],url=link,row=0))
        for code,emoji,label in [('auto','🌐','Ma langue / My language / 言語'),('FR','🇫🇷','FR'),('US','🇺🇸','EN'),('JP','🇯🇵','JP')]:
            b=discord.ui.Button(label=label,emoji=emoji,custom_id=f'wkc:dons:lang:{code}',row=1)
            async def cb(i,code=code):
                if not await allowed(i):return
                l=lang(i) if code=='auto' else code
                await answer(i,embed=panel(db,gid,l,link),view=view(l))
            b.callback=cb;v.add_item(b)
        for key,emoji in [('history','📊'),('mine','💎')]:
            b=discord.ui.Button(label=a[key],emoji=emoji,custom_id=f'wkc:dons:{key}',row=2)
            async def cb(i,key=key):
                if not await allowed(i):return
                l=lang(i)
                if key=='history':await answer(i,embed=history_embed(db,gid,l))
                else:await show_personal(i)
            b.callback=cb;v.add_item(b)
        return v
    async def show_personal(i):
        l=lang(i);a=t(l);v=discord.ui.View(timeout=300)
        for value,key in [(True,'show'),(False,'hide')]:
            b=discord.ui.Button(label=a[key],style=discord.ButtonStyle.secondary)
            async def cb(j,value=value):
                if j.user.id!=i.user.id or not await allowed(j):return
                await j.response.defer(ephemeral=True)
                async with lock:
                    if value and not d.eligible(db,gid,j.user.id):return await answer(j,a['noeligible'])
                    d.set_visible(db,gid,j.user.id,value)
                    try:await sync_member(j.guild,j.user);msg=a['public' if value else 'private']
                    except (discord.HTTPException,RuntimeError):msg=a['roleerror']
                await answer(j,msg,embed=personal(db,gid,j.user.id,l))
            b.callback=cb;v.add_item(b)
        await answer(i,embed=personal(db,gid,i.user.id,l),view=v)
    async def refresh(g,force=False):
        nonlocal last
        _,cid,mid=d.config(db,gid)
        if not cid or not mid:return False
        c=g.get_channel(cid)
        if not isinstance(c,discord.TextChannel) or c.category_id!=CATEGORY:raise RuntimeError('Salon soutien non reconnu.')
        e=panel(db,gid,'FR',link);sig=str(e.to_dict())+link
        if not force and sig==last:return True
        m=await c.fetch_message(mid)
        if m.author.id!=client.user.id or not m.embeds or m.embeds[0].footer.text!=MARK:raise RuntimeError('Message soutien non reconnu.')
        await m.edit(embed=e,view=view(public=True),allowed_mentions=discord.AllowedMentions.none());last=sig
        return True
    async def safe_refresh(g):
        try:return await refresh(g,True)
        except (discord.HTTPException,RuntimeError):LOG.warning('Actualisation du panneau soutien impossible');return False
    client.add_view(view(public=True))
    @tree.command(name='soutenir',description='Consulter le soutien communautaire Rebirth')
    async def soutenir(i:discord.Interaction):
        if await allowed(i):await answer(i,embed=panel(db,gid,lang(i),link),view=view(lang(i)))
    @tree.command(name='financement',description='Consulter le compteur mensuel')
    async def financement(i:discord.Interaction):
        if await allowed(i):await answer(i,embed=panel(db,gid,lang(i),link),view=view(lang(i)))
    @tree.command(name='donation',description='Accéder au lien PayPal et aux instructions')
    async def donation(i:discord.Interaction):
        if await allowed(i):await answer(i,t(lang(i))['how' if link else 'unconfigured'],view=view(lang(i)))
    @tree.command(name='mes_dons',description='Consulter ses participations et sa confidentialité')
    async def mes_dons(i:discord.Interaction):
        if await allowed(i):await show_personal(i)
    @tree.command(name='bilan_financier',description='Consulter les douze derniers mois de participations')
    async def bilan(i:discord.Interaction):
        if await allowed(i):await answer(i,embed=history_embed(db,gid,lang(i)))
    @tree.command(name='installer_dons',description='Créer uniquement le salon et le rôle de soutien Rebirth')
    @app_commands.default_permissions(administrator=True)
    async def installer(i:discord.Interaction):
        if not await allowed(i,True):return
        await i.response.defer(ephemeral=True)
        async with lock:
            g=i.guild;cat=g.get_channel(CATEGORY);rid,cid,mid=d.config(db,gid)
            if not isinstance(cat,discord.CategoryChannel):return await answer(i,'Catégorie PROJET REBIRTH introuvable.')
            try:
                # Refuse adoption of untracked resources or replacements of deleted tracked resources.
                if rid:safe_role(g)
                elif any(r.name==ROLE for r in g.roles):raise RuntimeError('Rôle homonyme non enregistré ; intervention manuelle requise.')
                if cid:
                    c=g.get_channel(cid)
                    if not isinstance(c,discord.TextChannel) or c.category_id!=CATEGORY or c.name!=CHANNEL:raise RuntimeError('Salon enregistré non reconnu.')
                elif any(c.name==CHANNEL for c in g.channels):raise RuntimeError('Salon homonyme non enregistré ; intervention manuelle requise.')
                if not rid:
                    r=await g.create_role(name=ROLE,permissions=discord.Permissions.none(),colour=discord.Colour(0xD4AF37),hoist=False,mentionable=False,reason='Installation soutien Rebirth autorisée');rid=r.id;d.set_config(db,gid,rid,cid,mid)
                if not cid:
                    overwrites=cat.overwrites
                    for target,ow in overwrites.items():
                        ow.send_messages=False;ow.create_public_threads=False;ow.create_private_threads=False;ow.send_messages_in_threads=False
                    ow=overwrites.get(g.me,discord.PermissionOverwrite());ow.view_channel=True;ow.send_messages=True;ow.read_message_history=True;ow.embed_links=True;overwrites[g.me]=ow
                    c=await g.create_text_channel(CHANNEL,category=cat,overwrites=overwrites,topic='Soutien facultatif — White Knight Chronicle Rebirth',reason='Installation soutien Rebirth autorisée');cid=c.id;d.set_config(db,gid,rid,cid,mid)
                if not mid:
                    # Recover the bot's unique panel if a previous publish succeeded before SQLite commit.
                    matches=[m async for m in c.history(limit=100) if m.author.id==client.user.id and m.embeds and m.embeds[0].footer.text==MARK]
                    if len(matches)>1:raise RuntimeError('Plusieurs panneaux trouvés ; intervention manuelle requise.')
                    m=matches[0] if matches else await c.send(embed=panel(db,gid,'FR',link),view=view(public=True),allowed_mentions=discord.AllowedMentions.none());mid=m.id;d.set_config(db,gid,rid,cid,mid)
                await refresh(g,True)
            except (discord.HTTPException,RuntimeError) as exc:
                LOG.warning('Installation soutien interrompue : %s',type(exc).__name__);return await answer(i,str(exc) if isinstance(exc,RuntimeError) else 'Installation interrompue : vérifier les droits du bot. Les ressources déjà enregistrées sont conservées.')
        await answer(i,f'Panneau disponible : <#{cid}>. Objectif mensuel : {eur(d.goal(db,gid,d.month()))}.')
    @tree.command(name='objectif_dons',description='Modifier l’objectif du mois courant et des suivants')
    @app_commands.default_permissions(administrator=True)
    async def objectif(i:discord.Interaction,montant:str):
        if not await allowed(i,True):return
        await i.response.defer(ephemeral=True)
        async with lock:
            try:d.set_goal(db,gid,d.cents(montant))
            except ValueError as exc:return await answer(i,str(exc))
            ok=await safe_refresh(i.guild)
        await answer(i,'Objectif enregistré.'+('' if ok else ' Panneau à actualiser.'))
    @tree.command(name='valider_don',description='Enregistrer un paiement EUR déjà vérifié dans PayPal')
    @app_commands.default_permissions(administrator=True)
    async def valider(i:discord.Interaction,joueur:discord.Member,reference:str,date_paiement:str,montant_brut:str,frais:str,confirmer:bool):
        if not await allowed(i,True):return
        if not confirmer or joueur.bot:return await answer(i,'Vérifie le paiement reçu dans PayPal puis confirme. Aucun paiement enregistré.')
        await i.response.defer(ephemeral=True)
        async with lock:
            try:ok=d.record(db,gid,joueur.id,reference,date_paiement,d.cents(montant_brut),d.cents(frais,True),i.user.id)
            except ValueError as exc:return await answer(i,str(exc))
            if not ok:return await answer(i,'Transaction déjà enregistrée. Aucun double comptage.')
            roleok=True
            if d.visible(db,gid,joueur.id):
                try:await sync_member(i.guild,joueur)
                except (RuntimeError,discord.HTTPException):roleok=False
            refreshed=await safe_refresh(i.guild)
            try:await joueur.send(t(language_for_member(joueur))['thanks'],allowed_mentions=discord.AllowedMentions.none());dm='MP envoyé.'
            except discord.HTTPException:dm='MP inaccessible ; /mes_dons disponible.'
        await answer(i,'Paiement enregistré. '+dm+('' if roleok else ' Rôle à resynchroniser.')+('' if refreshed else ' Panneau à actualiser.'))
    def language_for_member(m):
        from geonet.localization.rebirth_langues_data import preferred
        return preferred(db,m.id,[r.id for r in m.roles],'')
    @tree.command(name='rembourser_don',description='Enregistrer un remboursement effectivement débité dans PayPal')
    @app_commands.default_permissions(administrator=True)
    async def rembourser(i:discord.Interaction,paiement:str,reference:str,date_remboursement:str,montant_debite:str,total:bool,confirmer:bool):
        if not await allowed(i,True):return
        if not confirmer:return await answer(i,'Aucun remboursement enregistré.')
        await i.response.defer(ephemeral=True)
        async with lock:
            try:uid=d.refund(db,gid,paiement,reference,date_remboursement,d.cents(montant_debite),total,i.user.id)
            except ValueError as exc:return await answer(i,str(exc))
            if uid is None:return await answer(i,'Remboursement déjà enregistré.')
            m=i.guild.get_member(uid);roleok=True
            if m and d.config(db,gid)[0]:
                try:await sync_member(i.guild,m)
                except (RuntimeError,discord.HTTPException):roleok=False
            ok=await safe_refresh(i.guild)
        await answer(i,'Remboursement enregistré.'+('' if roleok else ' Rôle à resynchroniser.')+('' if ok else ' Panneau à actualiser.'))
    @tree.command(name='sync_dons',description='Resynchroniser le panneau et les rôles Donateur (sans appel PayPal)')
    @app_commands.default_permissions(administrator=True)
    async def sync(i:discord.Interaction):
        if not await allowed(i,True):return
        await i.response.defer(ephemeral=True)
        async with lock:
            try:r=safe_role(i.guild)
            except RuntimeError as exc:return await answer(i,str(exc))
            ids={m.id for m in r.members}|{x[0] for x in db.execute('SELECT uid FROM rebirth_don_visibility WHERE gid=? AND public=1',(gid,))};errors=0
            for uid in ids:
                m=i.guild.get_member(uid)
                if m is None:
                    try:m=await i.guild.fetch_member(uid)
                    except discord.NotFound:continue
                    except discord.HTTPException:errors+=1;continue
                try:await sync_member(i.guild,m)
                except (discord.HTTPException,RuntimeError):errors+=1
            ok=await safe_refresh(i.guild)
        await answer(i,f'Synchronisation : {len(ids)} compte(s), {errors} erreur(s). Panneau : {"OK" if ok else "à vérifier"}. Aucun accès API PayPal.')
    async def worker():
        await client.wait_until_ready()
        while not client.is_closed():
            try:
                g=client.get_guild(gid)
                if g:
                    async with lock:await refresh(g)
            except Exception:LOG.exception('Actualisation soutien interrompue')
            await asyncio.sleep(60)
    return worker
