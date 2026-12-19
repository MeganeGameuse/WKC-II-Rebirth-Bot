import asyncio
import importlib.util
import io
import pathlib
import sqlite3
import sys
import tempfile
import types
import unittest
from unittest.mock import AsyncMock, patch
from geonet.encyclopedia.rebirth_monster_photos_data import *
from geonet.encyclopedia.rebirth_encyclopedie_data import GameDB
from test_encyclopedie import mod as encyclopedia, Embed, View, Component, ns

# Real tiny PNG, no external dependency needed.
import struct,zlib
def png(rgb=b'\xff\x00\x00'):
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\x00'+rgb))+chunk(b'IEND',b'')

class DataTests(unittest.TestCase):
    def setUp(self):self.db=sqlite3.connect(':memory:');migrate(self.db);self.addCleanup(self.db.close)
    def add(self,uid=1,key='base_e0030',gid=42):return submit(self.db,gid,key,uid,png())[1]
    def test_pending_not_public(self):
        pid=self.add();self.assertIsNone(approved(self.db,42,'base_e0030'));self.assertEqual(pending(self.db,42),[pid])
    def test_approval_and_lock(self):
        pid=self.add();self.assertEqual(decide(self.db,42,pid,9,True),'approved');self.assertEqual(approved(self.db,42,'base_e0030'),(png(),'png','capture'))
        self.assertEqual(submit(self.db,42,'base_e0030',2,png())[0],'same');self.assertEqual(decide(self.db,42,pid,9,False),'closed')
    def test_replacement_pending_and_refusal_preserve_original(self):
        first=self.add();decide(self.db,42,first,9,True)
        status,pid=submit(self.db,42,'base_e0030',2,png(b'\x00\xff\x00'));self.assertEqual(status,'pending')
        self.assertEqual(approved(self.db,42,'base_e0030')[0],png())
        self.assertEqual(decide(self.db,42,pid,9,False),'rejected');self.assertEqual(current_id(self.db,42,'base_e0030'),first)
    def test_replace_and_keep_original(self):
        first=self.add();decide(self.db,42,first,9,True)
        new=png(b'\x00\xff\x00');_,pid=submit(self.db,42,'base_e0030',2,new)
        self.assertEqual(decide(self.db,42,pid,9,True),'approved');self.assertEqual(approved(self.db,42,'base_e0030')[0],new)
        self.assertEqual(get(self.db,42,first)[3],png());self.assertEqual(get(self.db,42,first)[6],'approved')
        migrate(self.db);self.assertEqual(current_id(self.db,42,'base_e0030'),pid)
        self.assertEqual(decide(self.db,42,first,9,True),'closed')
    def test_competing_replacements(self):
        first=self.add();decide(self.db,42,first,9,True)
        _,a=submit(self.db,42,'base_e0030',2,png(b'\x00\xff\x00'));_,b=submit(self.db,42,'base_e0030',3,png(b'\x00\x00\xff'))
        self.assertEqual(decide(self.db,42,b,9,True),'approved');self.assertEqual(decide(self.db,42,a,9,True),'closed');self.assertEqual(current_id(self.db,42,'base_e0030'),b)
    def test_migrate_legacy(self):
        c=sqlite3.connect(':memory:');self.addCleanup(c.close)
        c.execute("CREATE TABLE rebirth_monster_photos (id INTEGER PRIMARY KEY AUTOINCREMENT,guild_id INTEGER NOT NULL,monster TEXT NOT NULL,uid INTEGER NOT NULL,image BLOB,ext TEXT NOT NULL,source TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')),created TEXT NOT NULL,reviewer INTEGER,reviewed TEXT)")
        c.execute("CREATE UNIQUE INDEX rebirth_monster_photo_one ON rebirth_monster_photos(guild_id,monster) WHERE status='approved'")
        c.execute("INSERT INTO rebirth_monster_photos VALUES(1,42,'base_e0030',1,?,'png','capture','approved','old',9,'old')",(png(),))
        c.execute("INSERT INTO rebirth_monster_photos VALUES(2,42,'base_e0031',1,?,'png','capture','pending','old',NULL,NULL)",(png(),));c.commit()
        migrate(c);self.assertEqual(approved(c,42,'base_e0030')[0],png());self.assertEqual(pending(c,42),[2]);self.assertEqual(decide(c,42,2,9,True),'approved')
        _,pid=submit(c,42,'base_e0030',2,png(b'\x00\xff\x00'));self.assertEqual(decide(c,42,pid,9,True),'approved');migrate(c);self.assertEqual(current_id(c,42,'base_e0030'),pid)
    def test_stale_replacement(self):
        first=self.add();decide(self.db,42,first,9,True)
        _,pid=submit(self.db,42,'base_e0030',2,png(b'\x00\xff\x00'))
        with self.db:self.db.execute('UPDATE rebirth_monster_photos SET replaces_id=NULL WHERE id=?',(pid,))
        self.assertEqual(decide(self.db,42,pid,9,True),'stale');self.assertEqual(current_id(self.db,42,'base_e0030'),first)
    def test_sql_lock(self):
        pid=self.add();decide(self.db,42,pid,9,True)
        for sql in ('DELETE FROM rebirth_monster_photos WHERE id=?',"UPDATE rebirth_monster_photos SET image=NULL WHERE id=?"):
            with self.assertRaises(sqlite3.IntegrityError):
                with self.db:self.db.execute(sql,(pid,))
    def test_competing_requests(self):
        first=self.add();second=self.add(2);self.assertEqual(decide(self.db,42,second,9,True),'approved');self.assertEqual(get(self.db,42,first)[6],'rejected');self.assertIsNone(get(self.db,42,first)[3]);self.assertEqual(decide(self.db,42,first,9,True),'closed')
    def test_reject_allows_new(self):
        pid=self.add();self.assertEqual(decide(self.db,42,pid,9,False),'rejected');self.assertIsNone(get(self.db,42,pid)[3]);self.assertEqual(submit(self.db,42,'base_e0030',1,png())[0],'pending')
    def test_duplicate_and_limits(self):
        self.add();self.assertEqual(submit(self.db,42,'base_e0030',1,png())[0],'duplicate')
        self.add(key='base_e0031');self.add(key='base_e0042');self.assertEqual(submit(self.db,42,'base_e901',1,png())[0],'quota')
    def test_guild_isolation(self):
        pid=self.add();self.assertEqual(decide(self.db,43,pid,9,True),'closed');self.assertIsNone(approved(self.db,43,'base_e0030'))
    def test_invalid_images(self):
        for data in (b'not image',b'GIF89a',b'\x89PNG\r\n\x1a\n',b'\xff\xd8\xff'+b'a'*(MAX_IMAGE)+b'\xff\xd9'):
            self.assertEqual(submit(self.db,42,'base_e0030',1,data)[0],'invalid')
    def test_restart_migration(self):
        with tempfile.TemporaryDirectory() as d:
            path=pathlib.Path(d)/'community.sqlite3';c=sqlite3.connect(path);migrate(c);_,pid=submit(c,42,'base_e0030',1,png());c.close()
            c=sqlite3.connect(path);migrate(c);self.assertEqual(pending(c,42),[pid]);decide(c,42,pid,9,True);c.close()
            c=sqlite3.connect(path);migrate(c);self.assertEqual(approved(c,42,'base_e0030')[0],png());c.close()

class FakeHTTP(Exception):pass
class PhotoView:
    def __init__(self,timeout=None):self.timeout=timeout;self.children=[]
    def add_item(self,b):self.children.append(b)
    def stop(self):pass
class PhotoEmbed(Embed):
    def set_image(self,**kw):self.image=kw
fake=ns(ui=ns(View=PhotoView,Button=Component),ButtonStyle=ns(success=3,danger=4),Embed=PhotoEmbed,File=lambda f,filename:ns(data=f.read(),filename=filename),HTTPException=FakeHTTP,AllowedMentions=ns(none=lambda:None),app_commands=ns())
ROOT=pathlib.Path(__file__).resolve().parents[1]
with patch.dict(sys.modules,{'discord':fake,'geonet.localization.rebirth_langues':ns(language_for=lambda b,i:'FR')}):
    spec=importlib.util.spec_from_file_location('photo_ui_test',ROOT/'geonet/encyclopedia/rebirth_monster_photos.py');photos=importlib.util.module_from_spec(spec);spec.loader.exec_module(photos)

class ModerationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');migrate(self.db);self.addCleanup(self.db.close)
        self.owner=ns(id=9,send=AsyncMock());self.guild=ns(owner_id=9,owner=self.owner)
        self.base=ns(db=self.db,GID=42,client=ns(get_guild=lambda _:self.guild))
        _,self.pid=submit(self.db,42,'base_e0030',1,png())
    def interaction(self,uid,gid=None):return ns(user=ns(id=uid),guild_id=gid,response=ns(send_message=AsyncMock(),edit_message=AsyncMock()))
    async def test_owner_dm_and_persistent_buttons(self):
        self.assertTrue(await photos.notify_owner(self.base,self.pid));kwargs=self.owner.send.await_args.kwargs
        self.assertEqual(kwargs['file'].data,png());v=kwargs['view'];self.assertIsNone(v.timeout);self.assertEqual(v.children[0].custom_id,f'wkc:photo:{self.pid}:1')
        await v.children[0].callback(self.interaction(9));self.assertIsNotNone(approved(self.db,42,'base_e0030'))
    async def test_replacement_dm_and_owner_only(self):
        decide(self.db,42,self.pid,9,True)
        new=png(b'\x00\xff\x00');_,pid=submit(self.db,42,'base_e0030',2,new)
        self.assertTrue(await photos.notify_owner(self.base,pid));kwargs=self.owner.send.await_args.kwargs
        self.assertEqual([f.data for f in kwargs['files']],[png(),new]);self.assertEqual(len(kwargs['embeds']),2)
        view=kwargs['view'];await view.children[0].callback(self.interaction(2));self.assertEqual(approved(self.db,42,'base_e0030')[0],png())
        await view.children[0].callback(self.interaction(9));self.assertEqual(approved(self.db,42,'base_e0030')[0],new)
    async def test_reject_other_user_and_wrong_guild(self):
        v=photos.Review(self.base,self.pid)
        for i in (self.interaction(1),self.interaction(9,43)):
            await v.children[0].callback(i);i.response.send_message.assert_awaited_once()
        self.assertEqual(get(self.db,42,self.pid)[6],'pending')
    async def test_owner_dm_closed_retains_pending(self):
        self.owner.send.side_effect=FakeHTTP();self.assertFalse(await photos.notify_owner(self.base,self.pid));self.assertEqual(pending(self.db,42),[self.pid])
    async def test_reject_callback(self):
        v=photos.Review(self.base,self.pid);await v.children[1].callback(self.interaction(9));self.assertEqual(get(self.db,42,self.pid)[6],'rejected')
    async def test_encyclopedia_image_navigation(self):
        with patch.dict(sys.modules,{'geonet.encyclopedia.rebirth_monster_photos':photos}),patch.object(encyclopedia.discord,'Embed',PhotoEmbed):
            v=encyclopedia.EncyclopediaView(self.base,1,'FR',mode='detail',key='base_e0030',layout='full');self.assertIsNone(v.photo);self.assertTrue(any(getattr(b,'label','')=='Proposer une photo' for b in v.children))
            decide(self.db,42,self.pid,9,True)
            v=encyclopedia.EncyclopediaView(self.base,1,'FR',mode='detail',key='base_e0030',layout='full');self.assertEqual(v.content.image['url'],'attachment://monstre.png');self.assertEqual(v.files()[0].data,png());self.assertTrue(any(getattr(b,'label','')=='Proposer une autre photo' for b in v.children))
            j=v.state(lang='JP');self.assertEqual(j.files()[0].data,png());other=v.state(key='base_e0031',layout='full');self.assertEqual(other.files(),[])

class CommandTests(unittest.IsolatedAsyncioTestCase):
    async def test_owner_command_and_member_proposals(self):
        db=sqlite3.connect(':memory:');self.addCleanup(db.close);migrate(db)
        _,pid=submit(db,42,'base_e0030',1,png());decide(db,42,pid,9,True)
        cmds={};owner=ns(id=9,send=AsyncMock());guild=ns(owner_id=9,owner=owner)
        tree=ns(get_command=lambda n:cmds.get(n),add_command=lambda cmd:cmds.update({cmd.name:cmd}))
        base=ns(db=db,GID=42,client=ns(get_guild=lambda _:guild,add_view=lambda _:None),tree=tree,MEMBER='member',MOD=[],PROJECT=[],ORDER=['']*8,has_any=lambda *_:True)
        def command(name,description):return lambda f:ns(name=name,callback=f,autocomplete=getattr(f,'ac',None))
        def ac(**kw):
            def wrap(f):f.ac=kw['nom'];return f
            return wrap
        app=ns(command=command,autocomplete=ac,choices=lambda **kw:lambda f:f,default_permissions=lambda **kw:lambda f:f,Choice=lambda **kw:ns(**kw))
        with patch.object(photos,'app_commands',app),patch.object(photos.discord,'Interaction',object,create=True),patch.object(photos.discord,'Attachment',object,create=True):
            photos.install(base)
        def interact(uid):return ns(user=ns(id=uid,bot=False,guild_permissions=ns(manage_guild=True)),guild_id=42,response=ns(send_message=AsyncMock(),defer=AsyncMock()),followup=ns(send=AsyncMock()))
        new=png(b'\x00\xff\x00');image=ns(size=len(new),read=AsyncMock(return_value=new))
        i=interact(2);await cmds['modifier_photo_monstre'].callback(i,'base_e0030',image);i.response.send_message.assert_awaited_once();image.read.assert_not_awaited()
        self.assertEqual(await cmds['modifier_photo_monstre'].autocomplete(i,'Polkan'),[])
        with patch.object(photos,'app_commands',app):self.assertTrue(await cmds['photo_monstre'].autocomplete(i,'Polkan'))
        await cmds['photo_monstre'].callback(i,'base_e0030',image);self.assertEqual(len(pending(db,42)),1);self.assertEqual(approved(db,42,'base_e0030')[0],png())
        await cmds['modifier_photo_monstre'].callback(interact(9),'base_e0030',image);self.assertEqual(len(pending(db,42)),2);self.assertEqual(approved(db,42,'base_e0030')[0],png())
