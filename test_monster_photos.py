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
from rebirth_monster_photos_data import *
from rebirth_encyclopedie_data import GameDB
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
        self.assertEqual(submit(self.db,42,'base_e0030',2,png())[0],'locked');self.assertEqual(decide(self.db,42,pid,9,False),'closed')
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
with patch.dict(sys.modules,{'discord':fake,'rebirth_langues':ns(language_for=lambda b,i:'FR')}):
    spec=importlib.util.spec_from_file_location('photo_ui_test',ROOT/'rebirth_monster_photos.py');photos=importlib.util.module_from_spec(spec);spec.loader.exec_module(photos)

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
        with patch.dict(sys.modules,{'rebirth_monster_photos':photos}),patch.object(encyclopedia.discord,'Embed',PhotoEmbed):
            v=encyclopedia.EncyclopediaView(self.base,1,'FR',mode='detail',key='base_e0030');self.assertIsNone(v.photo);self.assertTrue(any(getattr(b,'label','')=='Proposer une photo' for b in v.children))
            decide(self.db,42,self.pid,9,True)
            v=encyclopedia.EncyclopediaView(self.base,1,'FR',mode='detail',key='base_e0030');self.assertEqual(v.content.image['url'],'attachment://monstre.png');self.assertEqual(v.files()[0].data,png());self.assertFalse(any(getattr(b,'label','')=='Proposer une photo' for b in v.children))
            j=v.state(lang='JP');self.assertEqual(j.files()[0].data,png());other=v.state(key='base_e0031');self.assertEqual(other.files(),[])
