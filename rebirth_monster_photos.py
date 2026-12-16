"""Owner-only DM moderation, persistent controls, no new channels or roles."""
import io
import logging
import discord
from discord import app_commands
from rebirth_encyclopedie_data import GameDB, name
from rebirth_langues import language_for
from rebirth_monster_photos_data import MAX_IMAGE, migrate, approved, get, pending, submit, decide

LOG=logging.getLogger(__name__)
GAME=GameDB()
WORDS={
 'FR':{'propose':'Proposer une photo','instructions':'Utilise `/photo_monstre` : sélectionne le monstre et joins une image PNG, JPG ou WebP (2 Mo maximum). Propose une capture que tu es autorisé à partager. La photo sera soumise au propriétaire du serveur.','locked':'Photo officielle validée et verrouillée.','invalid':'Image non reconnue ou trop volumineuse (2 Mo maximum).','missing':'Choisis un monstre précis dans les suggestions.','duplicate':'Tu as déjà une proposition en attente pour ce monstre.','quota':'Limite de propositions en attente atteinte. Réessaie après modération.','pending':'Photo envoyée au propriétaire pour validation.','saved':'Photo enregistrée en attente. MP du propriétaire indisponible : il peut relancer la validation avec /photos_en_attente.','capture':'Capture de jeu','guide':'Guide (source déclarée)','denied':'Action non autorisée.','approved':'Photo validée et verrouillée.','rejected':'Photo refusée. Une nouvelle proposition est possible.','closed':'Cette proposition a déjà été traitée.','photo':'Photo du monstre'},
 'US':{'propose':'Suggest a photo','instructions':'Use `/photo_monstre`: select the monster and attach a PNG, JPG or WebP (2 MB maximum). Only submit an image you are allowed to share. The server owner will review it.','locked':'Official photo approved and locked.','invalid':'Unsupported or oversized image (2 MB maximum).','missing':'Choose a specific monster from the suggestions.','duplicate':'You already have a pending submission for this monster.','quota':'Pending submission limit reached. Try again after moderation.','pending':'Photo sent to the owner for approval.','saved':'Photo queued. Owner DMs unavailable: the owner can retry with /photos_en_attente.','capture':'Game screenshot','guide':'Guide (declared source)','denied':'Unauthorized action.','approved':'Photo approved and locked.','rejected':'Photo declined. You can submit another.','closed':'This submission has already been reviewed.','photo':'Monster photo'},
 'JP':{'propose':'画像を提案','instructions':'`/photo_monstre` でモンスターを選び、PNG・JPG・WebP（最大2MB）を添付してください。共有が許可されている画像のみ送信してください。サーバー所有者が確認します。','locked':'承認済みの公式画像（変更不可）。','invalid':'画像形式が無効、または2MBを超えています。','missing':'候補からモンスターを1体選択してください。','duplicate':'このモンスターの画像はすでに審査待ちです。','quota':'審査待ちの上限に達しました。審査後に再試行してください。','pending':'所有者に画像を送信しました。','saved':'画像は審査待ちです。所有者へのDMが利用できません。/photos_en_attente から再送できます。','capture':'ゲーム画面','guide':'攻略本（申告された出典）','denied':'権限がありません。','approved':'画像を承認し、変更をロックしました。','rejected':'画像を却下しました。再提案できます。','closed':'この提案は処理済みです。','photo':'モンスター画像'}}

def text(lang,key):return WORDS.get(lang,WORDS['FR'])[key]
def attachment(data,ext):return discord.File(io.BytesIO(data),filename='monstre.'+ext)
def owner_allowed(base,i):
    guild=base.client.get_guild(base.GID)
    return bool(guild and i.user.id==guild.owner_id and (i.guild_id is None or i.guild_id==base.GID))

class Review(discord.ui.View):
    def __init__(self,base,pid):
        super().__init__(timeout=None)
        self.base=base;self.pid=pid
        for accept,label,style in [(True,'Valider définitivement',discord.ButtonStyle.success),(False,'Refuser',discord.ButtonStyle.danger)]:
            b=discord.ui.Button(label=label,style=style,custom_id=f'wkc:photo:{pid}:{int(accept)}')
            async def clicked(i,accept=accept):
                if not owner_allowed(base,i):return await i.response.send_message(text('FR','denied'),ephemeral=True)
                row=get(base.db,base.GID,pid)
                if accept and row and row[6]=='pending':
                    entity=GAME.entity(row[1])
                    if not entity or entity['kind']!='monster':
                        return await i.response.send_message('Monstre absent du catalogue actuel. Validation impossible.',ephemeral=True)
                result=decide(base.db,base.GID,pid,i.user.id,accept)
                if result=='closed':return await i.response.send_message(text('FR','closed'),ephemeral=True)
                await i.response.edit_message(content=text('FR',result),view=None)
                self.stop()
            b.callback=clicked;self.add_item(b)

async def notify_owner(base,pid):
    row=get(base.db,base.GID,pid)
    guild=base.client.get_guild(base.GID)
    if not row or row[6]!='pending' or not guild:return False
    entity=GAME.entity(row[1]);title=name(entity,'FR') if entity else 'Monstre non retrouvé'
    try:
        owner=guild.owner or await base.client.fetch_user(guild.owner_id)
        e=discord.Embed(title='📸 Photo à valider — '+title[:180],description='Vérifie le monstre et les droits de partage. La validation est définitive.',colour=0xD4AF37)
        e.add_field(name='Proposé par',value=f'<@{row[2]}>',inline=True)
        e.add_field(name='Source déclarée',value=text('FR',row[5]),inline=True)
        e.set_image(url='attachment://monstre.'+row[4])
        await owner.send(embed=e,file=attachment(row[3],row[4]),view=Review(base,pid),allowed_mentions=discord.AllowedMentions.none())
        return True
    except discord.HTTPException:
        LOG.warning('Photo proposal %s queued; owner DM unavailable',pid);return False

def install(base):
    migrate(base.db)
    for pid in pending(base.db,base.GID):base.client.add_view(Review(base,pid))
    async def ac(i:discord.Interaction,current:str):
        if i.guild_id!=base.GID or not (i.user.guild_permissions.manage_guild or base.has_any(i.user,[base.MEMBER]+base.MOD+base.PROJECT+[base.ORDER[7]])):return []
        lang=language_for(base,i)
        return [app_commands.Choice(name=name(r,lang)[:100],value=r['id']) for r in GAME.search(current,'monster',25) if not approved(base.db,base.GID,r['id'])]
    @app_commands.command(name='photo_monstre',description='Proposer une photo de monstre / Suggest a monster photo / 画像を提案')
    @app_commands.autocomplete(nom=ac)
    @app_commands.choices(source=[app_commands.Choice(name='Capture de jeu / Screenshot / ゲーム画面',value='capture'),app_commands.Choice(name='Guide avec autorisation / Authorized guide / 許可済み攻略本',value='guide')])
    async def photo_monstre(i:discord.Interaction,nom:str,image:discord.Attachment,source:str='capture'):
        lang=language_for(base,i)
        if i.guild_id!=base.GID:return await i.response.send_message(text(lang,'denied'),ephemeral=True)
        rows=GAME.resolve(nom,'monster')
        if len(rows)!=1:return await i.response.send_message(text(lang,'missing'),ephemeral=True)
        key=rows[0]['id']
        if approved(base.db,base.GID,key):return await i.response.send_message(text(lang,'locked'),ephemeral=True)
        if image.size>MAX_IMAGE:return await i.response.send_message(text(lang,'invalid'),ephemeral=True)
        await i.response.defer(ephemeral=True)
        try:data=await image.read()
        except discord.HTTPException:return await i.followup.send(text(lang,'invalid'),ephemeral=True)
        status,pid=submit(base.db,base.GID,key,i.user.id,data,source)
        if status=='pending' and not await notify_owner(base,pid):status='saved'
        await i.followup.send(text(lang,status),ephemeral=True)
    @app_commands.command(name='photos_en_attente',description='Propriétaire : renvoyer en MP les propositions de photos en attente')
    @app_commands.default_permissions(administrator=True)
    async def photos_en_attente(i:discord.Interaction,apres:int=0):
        if not owner_allowed(base,i) or i.guild_id!=base.GID:return await i.response.send_message(text('FR','denied'),ephemeral=True)
        await i.response.defer(ephemeral=True)
        ids=pending(base.db,base.GID,limit=5,after=max(0,apres));sent=0
        for pid in ids:sent+=int(await notify_owner(base,pid))
        await i.followup.send(f'{sent}/{len(ids)} proposition(s) renvoyée(s) en MP.'+(f' Pour la suite : /photos_en_attente apres:{ids[-1]}' if len(ids)==5 else ''),ephemeral=True)
    for cmd in (photo_monstre,photos_en_attente):
        if base.tree.get_command(cmd.name):LOG.warning('Photo command conflict: %s',cmd.name)
        else:base.tree.add_command(cmd)
