import importlib.util
import pathlib
import sqlite3
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch
import geonet.localization.rebirth_langues_data as data
from geonet.tutorials.rebirth_tutoriels_traductions import TRANSLATIONS


def ns(**kw): return types.SimpleNamespace(**kw)
class Embed:
    def __init__(self,**kw): self.kw=kw
    def set_footer(self,**kw): self.kw['footer']=kw
    def to_dict(self): return self.kw
class View:
    def __init__(self,timeout): self.timeout=timeout; self.children=[]
    def add_item(self,item): self.children.append(item)
class Button:
    def __init__(self,**kw): self.__dict__.update(kw)
fake=ns(ui=ns(View=View,Button=Button),ButtonStyle=ns(secondary=2),Embed=Embed,
        AllowedMentions=ns(none=lambda:'none'),app_commands=ns())

def load(name):
    with patch.dict(sys.modules,{'discord':fake}):
        spec=importlib.util.spec_from_file_location(name+'_test',pathlib.Path(__file__).resolve().parents[1]/(name.replace('.','/')+'.py'))
        module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module
lang=load('geonet.localization.rebirth_langues'); tuto=load('geonet.tutorials.rebirth_tutoriels'); players=load('geonet.community.rebirth_players')
FR,US,JP=data.ROLE_LANG.keys()

class LangTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.execute('CREATE TABLE profiles(uid INTEGER PRIMARY KEY)')
        players.migrate(self.db); data.migrate(self.db)
        self.base=ns(db=self.db,GID=lang.GUILD_ID,client=ns(user=ns(id=77)))
    def tearDown(self): self.db.close()
    def post(self,**kw):
        args=dict(id=42,author=ns(id=77),guild=ns(id=lang.GUILD_ID),channel=ns(id=123),content='Bonjour',embeds=[],components=[],attachments=[])
        args.update(kw); return ns(**args)
    def interaction(self,message=None,roles=(US,),locale='fr',guild=lang.GUILD_ID):
        return ns(guild_id=guild,message=message or self.post(),user=ns(id=4,roles=[ns(id=r) for r in roles]),locale=locale,response=ns(send_message=AsyncMock()))
    def test_role_defaults(self):
        for r,v in data.ROLE_LANG.items(): self.assertEqual(data.preferred(self.db,4,[r],'fr'),v)
    def test_locale_and_multi_role(self):
        self.assertEqual(data.preferred(self.db,4,[],'ja'),'JP')
        self.assertEqual(data.preferred(self.db,4,[US,JP],'en-US'),'US')
        self.assertEqual(data.preferred(self.db,4,[US,JP],'fr'),'US')
    def test_profile_explicit_over_role(self):
        players.update_preferences(self.db,4,'','FR',False)
        self.assertEqual(data.preferred(self.db,4,[US],'en-US'),'FR')
        players.update_preferences(self.db,4,'','JP',False)
        self.assertEqual(data.preferred(self.db,4,[US],'en-US'),'JP')
    def test_default_profile_row_does_not_mask_role(self):
        players.update_details(self.db,4,'Lance',None,'','')
        self.assertEqual(data.preferred(self.db,4,[JP],'fr'),'JP')
    def test_legacy_migration(self):
        db=sqlite3.connect(':memory:')
        db.executescript("CREATE TABLE rebirth_player_extra(uid INTEGER PRIMARY KEY,language TEXT,timezone TEXT,private INTEGER); INSERT INTO rebirth_player_extra VALUES(1,'JP','',0),(2,'FR','',0),(3,'FR','Europe/Paris',0)")
        data.migrate_preferences(db); data.migrate_preferences(db)
        self.assertEqual(data.preferred(db,1,[US]),'JP');self.assertEqual(data.preferred(db,2,[US]),'US');self.assertEqual(data.preferred(db,3,[US]),'FR'); db.close()
    def test_translations_complete(self):
        self.assertEqual(len(TRANSLATIONS),4)
        for (number,code),(title,body) in TRANSLATIONS.items():
            self.assertLessEqual(len(body),4096); self.assertLessEqual(len(title),256)
            self.assertEqual(tuto.tutorial_embed(number,code).kw['description'],body)
            if number==2:
                for token in ('BLUS30784','BCJS30042','BCES01085','1.15','PS3_GAME','PARAM.SFO','USRDIR','PS3_DISC.SFB'):
                    self.assertIn(token,body)
            else: self.assertIn('PS3UPDAT.PUP',body)
    def test_translation_links(self):
        import re
        for (number,code),(_,body) in TRANSLATIONS.items():
            urls=lambda s:set(re.findall(r'https://[^\s)]+',s))
            self.assertEqual(urls(body),urls(tuto.TUTORIALS[number][1]))
    def test_generic_saved_and_scoped(self):
        m=self.post(); key=lang.key_for(m); digest=lang.digest_for(m)
        data.save(self.db,key,digest,'EN','Hello','JP','こんにちは')
        self.assertEqual(lang.render_post(self.db,m,'FR')['content'],'Bonjour')
        self.assertEqual(lang.render_post(self.db,m,'JP')['embed'].kw['description'],'こんにちは')
        self.assertIsNone(lang.render_post(self.db,self.post(id=43),'JP'))
        self.assertIsNone(lang.render_post(self.db,self.post(content='Modifié'),'JP'))
    def test_generic_rejects_unsafe_overwrite(self):
        self.assertTrue(lang.static_post(self.post(),77))
        for m in (self.post(author=ns(id=78)),self.post(attachments=[1]),self.post(components=[ns(children=[ns(custom_id='session:join')])])):
            self.assertFalse(lang.static_post(m,77))
        buttons=[ns(custom_id=f'wkc:lang:post:{c}') for c,_,_ in lang.BUTTONS]
        self.assertTrue(lang.static_post(self.post(components=[ns(children=buttons)]),77))
    def test_generic_invalid_fields(self):
        with self.assertRaises(ValueError): data.save(self.db,(1,2,3),'x','EN',' ','JP','JP')
    async def test_persistent_buttons_and_ephemeral(self):
        view=lang.make_view(self.base,'tuto1',lambda i,l:{'content':l})
        self.assertIsNone(view.timeout); self.assertEqual(len(set(b.custom_id for b in view.children)),4)
        i=self.interaction(); await view.children[0].callback(i)
        i.response.send_message.assert_awaited_once_with(content='US',ephemeral=True,allowed_mentions='none')
        i=self.interaction(); await view.children[3].callback(i)
        i.response.send_message.assert_awaited_once_with(content='JP',ephemeral=True,allowed_mentions='none')
        self.assertEqual(data.preferred(self.db,4,[US]),'US')
    async def test_wrong_guild_or_author(self):
        view=lang.make_view(self.base,'test',lambda i,l: self.fail('unexpected rendering'))
        for i in (self.interaction(guild=1), self.interaction(message=self.post(author=ns(id=88)))):
            await view.children[0].callback(i)
            self.assertTrue(i.response.send_message.call_args.kwargs['ephemeral'])
    async def test_update_preserves_existing_other_buttons(self):
        view=lang.make_view(self.base,'tuto2',lambda i,l:None)
        msg=ns(author=ns(id=77),embeds=[ns(title='⚜️ ARCHIVES ROYALES — TUTORIEL 02')],components=[ns(children=[ns(custom_id='other')])],edit=AsyncMock())
        thread=ns(id=42,archived=False,locked=False,fetch_message=AsyncMock(return_value=msg))
        with self.assertRaises(ValueError): await tuto.update_existing(thread,77,2,view)
        msg.edit.assert_not_awaited()
        msg.components=[]; await tuto.update_existing(thread,77,2,view)
        self.assertIs(msg.edit.call_args.kwargs['view'],view)
    async def test_publish_includes_buttons(self):
        async def archives(**kw):
            if False: yield None
        guild=ns(active_threads=AsyncMock(return_value=[]))
        forum=ns(id=tuto.FORUM_ID,flags=ns(require_tag=False),archived_threads=archives,create_thread=AsyncMock(return_value=ns(thread='new')))
        view=lang.make_view(self.base,'tuto1',lambda i,l:None)
        await tuto.publish(guild,forum,1,view)
        self.assertIs(forum.create_thread.call_args.kwargs['view'],view)
