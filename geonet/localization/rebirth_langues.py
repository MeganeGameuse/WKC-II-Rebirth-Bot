"""Lecture privée des publications, sans traduction externe ni édition publique au clic."""
import asyncio
import discord
import geonet.localization.rebirth_i18n as i18n
from discord import app_commands
from geonet.localization.rebirth_langues_data import preferred, migrate, save, get, fingerprint

GUILD_ID = 1580189456529494162
BUTTONS = (('auto','🌐','Ma langue / My language / 言語'),('FR','🇫🇷','Français'),('US','🇺🇸','English'),('JP','🇯🇵','日本語'))


def language_for(base, i):
    return preferred(base.db, i.user.id, [r.id for r in getattr(i.user,'roles',())], i.locale)


def make_view(base, namespace, render):
    view = discord.ui.View(timeout=None)
    for code, emoji, label in BUTTONS:
        button = discord.ui.Button(label=label, emoji=emoji, style=discord.ButtonStyle.secondary,
                                   custom_id=f'wkc:lang:{namespace}:{code}')
        async def callback(i, code=code):
            if (i.guild_id != GUILD_ID or base.GID != GUILD_ID or i.message is None
                    or base.client.user is None or i.message.author.id != base.client.user.id):
                return await i.response.send_message('Publication Rebirth non reconnue.', ephemeral=True)
            lang = language_for(base,i) if code=='auto' else code
            result = render(i,lang)
            if result is None:
                return await i.response.send_message('Traduction indisponible / Translation unavailable / 翻訳は利用できません。', ephemeral=True)
            await i.response.send_message(**result, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())
        button.callback=callback
        view.add_item(button)
    return view


def key_for(message):
    return (message.guild.id, message.channel.id, message.id)


def digest_for(message):
    return fingerprint(message.content,[e.to_dict() for e in message.embeds])


def static_post(message, bot_id):
    """Ne jamais écraser une interface fonctionnelle ni traduire un message d'un tiers."""
    if message.author.id!=bot_id or message.attachments or len(message.embeds)>1:
        return False
    if not message.content and not message.embeds:
        return False
    ids=[getattr(c,'custom_id',None) for row in message.components for c in row.children]
    allowed={f'wkc:lang:post:{code}' for code,_,_ in BUTTONS}
    return not ids or (len(ids)==len(allowed) and set(ids)==allowed)


def render_post(db,message,lang):
    row=get(db,key_for(message))
    if not row or row[0]!=digest_for(message):
        return None
    if lang=='FR':
        result={}
        if message.content: result['content']=message.content
        if message.embeds: result['embed']=message.embeds[0]
        return result
    title,body=(row[1:3] if lang=='US' else row[3:5])
    embed=discord.Embed(title=title,description=body,colour=0xD4AF37)
    embed.set_footer(text='White Knight Chronicles II — Rebirth')
    return {'embed':embed}


def install_posts(base):
    """Attacher des traductions fournies par le staff à tout post statique du bot."""
    migrate(base.db)
    view=make_view(base,'post',lambda i,lang: render_post(base.db,i.message,lang))
    base.client.add_view(view)
    lock=asyncio.Lock()
    def authorized(i):
        return (i.guild_id==GUILD_ID and base.GID==GUILD_ID and i.guild is not None
                and (i.user.id==i.guild.owner_id or i.user.guild_permissions.administrator))
    class TranslationModal(discord.ui.Modal,title='Traductions du post Rebirth'):
        def __init__(self,i,message):
            super().__init__(timeout=300)
            self.uid=i.user.id; self.channel_id=i.channel_id; self.message_id=message.id
            self.digest=digest_for(message)
            old=get(base.db,key_for(message))
            defaults=old[1:] if old else (None,)*4
            self.fields=[]
            for label,limit,default in zip(('English — Title','English — Text','日本語 — タイトル','日本語 — 本文'),(256,4000,256,4000),defaults):
                field=discord.ui.TextInput(label=label,max_length=limit,default=default,style=discord.TextStyle.paragraph if limit==4000 else discord.TextStyle.short)
                self.fields.append(field); self.add_item(field)
        async def on_submit(self,i):
            if not authorized(i) or i.user.id!=self.uid or i.channel_id!=self.channel_id:
                return await i18n.send(i,'Action non autorisée.',ephemeral=True)
            await i.response.defer(ephemeral=True)
            async with lock:
                try:
                    msg=await i.channel.fetch_message(self.message_id)
                    if not static_post(msg,base.client.user.id) or digest_for(msg)!=self.digest:
                        raise ValueError('Le post a changé ou possède des boutons fonctionnels. Aucune modification.')
                    save(base.db,key_for(msg),self.digest,*(f.value for f in self.fields))
                    await msg.edit(view=make_view(base,'post',lambda i,lang: render_post(base.db,i.message,lang)))
                    await i18n.followup(i,'✅ Traductions enregistrées et boutons ajoutés au post existant.',ephemeral=True)
                except ValueError as exc:
                    await i18n.followup(i,str(exc),ephemeral=True)
                except discord.HTTPException:
                    await i18n.followup(i,'Discord a refusé la mise à jour. Relance la commande après vérification.',ephemeral=True)
    @base.tree.command(name='traductions_post',description='Admin : ajouter les traductions EN et JP à un post du bot dans ce salon')
    @app_commands.default_permissions(administrator=True)
    async def traductions_post(i:discord.Interaction,message_id:str):
        if not authorized(i):
            return await i18n.send(i,'Commande réservée aux administrateurs Rebirth.',ephemeral=True)
        if not isinstance(i.channel,(discord.TextChannel,discord.Thread)) or not message_id.isdigit() or not 0<int(message_id)<2**63:
            return await i18n.send(i,'Utilise cette commande dans le salon du post avec son identifiant numérique.',ephemeral=True)
        try:
            msg=await i.channel.fetch_message(int(message_id))
        except discord.HTTPException:
            return await i18n.send(i,'Message introuvable dans ce salon.',ephemeral=True)
        if not static_post(msg,base.client.user.id):
            return await i18n.send(i,'Post statique du bot uniquement, sans pièce jointe ni boutons existants autres que les langues.',ephemeral=True)
        await i.response.send_modal(TranslationModal(i,msg))
