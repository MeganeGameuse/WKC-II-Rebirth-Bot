import importlib.util
import pathlib
import sqlite3
import sys
import types
import unittest
from unittest.mock import AsyncMock,patch
from geonet.editorial import rebirth_editorial_data as d


def ns(**kw): return types.SimpleNamespace(**kw)
class Embed:
    def __init__(self,**kw): self.__dict__.update(kw); self.fields=[]; self.footer=ns(text=None)
    def set_footer(self,**kw): self.footer=ns(**kw)
    def add_field(self,**kw): self.fields.append(kw)
class TextChannel: pass
class ForumChannel: pass
class VoiceChannel: pass
class Thread: pass
fake=ns(Embed=Embed,TextChannel=TextChannel,ForumChannel=ForumChannel,VoiceChannel=VoiceChannel,Thread=Thread,AllowedMentions=ns(none=lambda:'none'),app_commands=ns())
lang=ns(make_view=lambda *a:None,language_for=lambda *a:'FR',BUTTONS=[('auto','',''),('FR','',''),('US','',''),('JP','','')])
notifications=ns(CATALOG={'monstre':'','photo_monstre':'','encyclopedie':'','objet':'','materiau':'','salons':''})
with patch.dict(sys.modules,{'discord':fake,'geonet.localization.rebirth_langues':lang,'geonet.core.rebirth_notifications':notifications}):
    spec=importlib.util.spec_from_file_location('editorial_test',pathlib.Path(__file__).resolve().parents[1]/'geonet/editorial/rebirth_editorial.py');ed=importlib.util.module_from_spec(spec);spec.loader.exec_module(ed)
    ed.player_commands=lambda room: ['monstre'] if room['key']=='monstres-et-butins' else []

def async_iter(items):
    async def gen(**kwargs):
        for item in items:yield item
    return gen

class DataTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(d.ROOMS),46);self.assertEqual(len(d.CATEGORIES),9)
        self.assertEqual(sum(r['kind']=='voice' for r in d.ROOMS.values()),4)
        self.assertEqual(sum(r['kind']=='forum' for r in d.ROOMS.values()),16)
        self.assertEqual(sum(d.publishable(r) for r in d.ROOMS.values()),35)
        self.assertEqual(len(set(r['id'] for r in d.ROOMS.values())),46)
    def test_translations(self):
        for r in d.ROOMS.values():
            for lang in ('FR','US','JP'):
                self.assertTrue(r['texts'][lang]);self.assertLess(len(r['texts'][lang]),4096)
                self.assertLess(len(ed.embed_for(r,lang).title),256)
        self.assertEqual(ed.public_language(d.ROOMS['village-square-en']),'US')
    def test_review(self):
        db=sqlite3.connect(':memory:');d.migrate(db);self.assertIsNone(d.reviewed(db,'annonces'));d.review(db,'annonces',1,'conserver');self.assertEqual(d.reviewed(db,'annonces'),'conserver');d.review(db,'annonces',1,'publie');self.assertEqual(d.reviewed(db,'annonces'),'publie');db.close()
    def test_registry(self):
        db=sqlite3.connect(':memory:');d.migrate(db);d.migrate(db)
        self.assertTrue(d.reserve(db,'annonces',1));self.assertFalse(d.reserve(db,'annonces',1));self.assertEqual(d.get(db,'annonces'),(1,None,None,'pending'))
        d.save(db,'annonces',1,None,10,5,'publier');d.save(db,'annonces',1,None,10,5,'actualiser')
        self.assertEqual(d.get(db,'annonces'),(1,None,10,'published'));self.assertEqual(db.execute('SELECT count(*) FROM rebirth_editorial_log').fetchone()[0],2);db.close()

class PublishTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');d.migrate(self.db)
        self.base=ns(GID=d.GUILD_ID,db=self.db,client=ns(user=ns(id=77)))
        self.guild=ns(id=d.GUILD_ID,owner_id=1,me=object(),roles=[],members=[],active_threads=AsyncMock(return_value=[]),fetch_channel=AsyncMock())
        self.room=d.ROOMS['annonces'];self.ch=self.channel(self.room);self.guild.get_channel=lambda cid:self.ch if cid==self.ch.id else None
    def tearDown(self): self.db.close()
    def message(self,key='annonces',author=77,components=()):
        return ns(id=123,author=ns(id=author),content='',attachments=[],embeds=[ed.embed_for(d.ROOMS[key],'FR')],components=components,edit=AsyncMock(),jump_url='url')
    def channel(self,room):
        ch=(ForumChannel() if room['kind']=='forum' else VoiceChannel() if room['kind']=='voice' else TextChannel());ch.id=room['id'];ch.name=room['name'];ch.category_id=room['category'];ch.permissions_for=lambda _:ns(view_channel=True,read_message_history=True,send_messages=True,embed_links=True);ch.history=async_iter([]);ch.fetch_message=AsyncMock(return_value=self.message(room['key']));ch.send=AsyncMock(return_value=self.message(room['key']));ch.flags=ns(require_tag=False);ch.available_tags=[];ch.archived_threads=async_iter([]);ch.create_thread=AsyncMock();return ch
    async def call(self,actor=1):return await ed.publish(self.base,self.guild,self.ch,self.room,actor,'view')
    def test_owner(self):
        self.assertTrue(ed.owner(self.base,ns(guild=self.guild,user=ns(id=1))))
        self.assertFalse(ed.owner(self.base,ns(guild=self.guild,user=ns(id=2))))
    async def test_publish_then_update(self):
        msg,state=await self.call();self.assertEqual(state,'publiée');self.assertEqual(d.get(self.db,'annonces'),(self.ch.id,None,123,'published'));self.ch.send.assert_awaited_once();self.assertEqual(self.ch.send.call_args.kwargs['allowed_mentions'],'none')
        msg,state=await self.call();self.assertEqual(state,'actualisée');self.ch.send.assert_awaited_once();msg.edit.assert_awaited_once()
    async def test_admin_not_owner(self):
        with self.assertRaises(ValueError):await self.call(2)
        self.ch.send.assert_not_awaited()
    async def test_protected(self):
        self.room=d.ROOMS['sessions-coop'];self.ch=self.channel(self.room)
        with self.assertRaises(ValueError):await self.call()
        self.ch.send.assert_not_awaited()
    async def test_renamed(self):
        self.ch.name='other'
        with self.assertRaises(ValueError):await self.call()
        self.ch.send.assert_not_awaited()
    async def test_permissions(self):
        self.ch.permissions_for=lambda _:ns(view_channel=True,read_message_history=False,send_messages=True,embed_links=True)
        with self.assertRaises(ValueError):await self.call()
        self.ch.send.assert_not_awaited()
    async def test_find_existing_without_registry(self):
        msg=self.message();self.ch.history=async_iter([msg]);_,state=await self.call();self.assertEqual(state,'actualisée');self.ch.send.assert_not_awaited();msg.edit.assert_awaited_once()
    async def test_unknown_components(self):
        self.ch.history=async_iter([self.message(components=[ns(children=[ns(custom_id='other')])])])
        with self.assertRaises(ValueError):await self.call()
        self.ch.send.assert_not_awaited()
    async def test_two_markers(self):
        self.ch.history=async_iter([self.message(),self.message()])
        with self.assertRaises(ValueError):await self.call()
        self.ch.send.assert_not_awaited()
    async def test_pending_failure(self):
        self.ch.send.side_effect=RuntimeError('connection failed')
        with self.assertRaises(RuntimeError):await self.call()
        self.assertEqual(d.get(self.db,'annonces')[3],'pending')
        with self.assertRaises(ValueError):await self.call()
        self.ch.send.assert_awaited_once()
    async def test_pending_recover(self):
        d.reserve(self.db,'annonces',self.ch.id);self.ch.history=async_iter([self.message()]);_,state=await self.call();self.assertEqual(state,'actualisée');self.ch.send.assert_not_awaited()
    async def test_missing_registered(self):
        d.save(self.db,'annonces',self.ch.id,None,123,1,'publier');self.ch.fetch_message.side_effect=RuntimeError('gone')
        with self.assertRaises(RuntimeError):await self.call()
        self.ch.send.assert_not_awaited()
    def forum(self):
        self.room=d.ROOMS['monstres-et-butins'];self.ch=self.channel(self.room);t=Thread();t.id=456;t.parent_id=self.ch.id;t.name='[REBIRTH] Guide — monstres-et-butins';t.archived=False;t.locked=False;t.fetch_message=AsyncMock(return_value=self.message('monstres-et-butins'));self.ch.create_thread.return_value=ns(thread=t,message=self.message('monstres-et-butins'));return t
    async def test_forum(self):
        t=self.forum();_,state=await self.call();self.assertEqual(state,'publiée');self.assertEqual(d.get(self.db,self.room['key']),(self.ch.id,t.id,123,'published'));self.ch.create_thread.assert_awaited_once();self.ch.send.assert_not_awaited()
    async def test_archived_forum(self):
        t=self.forum();t.archived=True;self.ch.archived_threads=async_iter([t])
        with self.assertRaises(ValueError):await self.call()
        self.ch.create_thread.assert_not_awaited()
    async def test_required_tag(self):
        self.forum();self.ch.flags.require_tag=True
        with self.assertRaises(ValueError):await self.call()
        self.ch.create_thread.assert_not_awaited();tag=ns(name='Guide',moderated=False);self.ch.available_tags=[tag];await self.call();self.assertEqual(self.ch.create_thread.call_args.kwargs['applied_tags'],[tag])
    async def test_homonym_other_author(self):
        t=self.forum();t.fetch_message.return_value=self.message('monstres-et-butins',author=5);self.guild.active_threads.return_value=[t]
        with self.assertRaises(ValueError):await self.call()
        self.ch.create_thread.assert_not_awaited()
