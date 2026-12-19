import asyncio
import importlib.util
import pathlib
import sqlite3
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch
from test_encyclopedie import mod, Embed, ns
import geonet.localization

ROOT=pathlib.Path(__file__).resolve().parents[1]
class PolishTests(unittest.TestCase):
    def test_no_internal_ids_visible(self):
        import re
        for lang in ('FR','US','JP'):
            for r in mod.DB.search('',limit=1000):
                v=mod.EncyclopediaView(None,1,lang,mode='detail',key=r['id'])
                visible=[v.content.title,v.content.description,*[f['value'] for f in v.content.fields]]
                for c in v.children:
                    for opt in getattr(c,'options',[]): visible.extend([opt.label,opt.description])
                self.assertNotRegex('\n'.join(visible),r'base_e\d+|itm\d+_\d+|\b[A-F0-9]{8}\b|\bf02\b|\bqs1001\b')
            v=mod.EncyclopediaView(None,1,lang,mode='results',kind='monster')
            self.assertNotIn('base_e',v.content.description)
            self.assertTrue(any(opt.value.startswith('base_e') for c in v.children for opt in getattr(c,'options',[])))
    def test_partial_kibble_reference(self):
        v=mod.EncyclopediaView(None,1,'FR',mode='detail',key='itm31_000053')
        self.assertIn('Kibble — Scénario (certains groupes)',v.content.fields[0]['value'])
        v=mod.EncyclopediaView(None,1,'FR',mode='detail',key='base_e0031',layout='full')
        self.assertIn('Fleur de maka — Scénario (certains groupes)',v.content.fields[1]['value'])
        self.assertEqual(v.content.fields[0]['value'].count('1–110'),1)
    def test_multiple_hp_values_preserved(self):
        self.assertEqual(mod.hp_text([dict(base_hp=10),dict(base_hp=20),dict(base_hp=10)],5,'FR'),'Selon le profil : 10 / 20')
    def test_autocomplete_label_no_id(self):
        r=mod.DB.entity('base_e0031');self.assertEqual(mod.display_name(r,'FR')+' • '+mod.category(r,'FR'),'Kibble • Monstre')

class HTTPException(Exception): pass
class Forbidden(HTTPException): pass
class Tree:
    def __init__(self): self.commands={'portail':object(),'encyclopedie':object(),'monstre':object(),'objet':object(),'materiau':object()}
    def command(self,name,**kwargs):
        def deco(fn):self.commands[name]=fn;return fn
        return deco
    def get_command(self,n):return self.commands.get(n)

fake=ns(Embed=Embed,Interaction=object,HTTPException=HTTPException,Forbidden=Forbidden,AllowedMentions=ns(none=lambda:None),app_commands=ns(choices=lambda **k:lambda f:f,Choice=type('Choice',(),{'__class_getitem__':classmethod(lambda cls,k:cls),'__init__':lambda self,**k:None})))
fake_i18n=ns(dm=AsyncMock(),send=AsyncMock(),followup=AsyncMock())
with patch.dict(sys.modules,{'discord':fake,'geonet.localization.rebirth_i18n':fake_i18n}):
    spec=importlib.util.spec_from_file_location('notification_polish',ROOT/'geonet/core/rebirth_notifications.py');notice=importlib.util.module_from_spec(spec);spec.loader.exec_module(notice)
class NoticeTests(unittest.IsolatedAsyncioTestCase):
    async def test_updates_once_and_only_opted_in(self):
        db=sqlite3.connect(':memory:');self.addCleanup(db.close)
        members={k:ns(id=k,bot=False,guild_permissions=ns(manage_guild=True)) for k in (1,2,3)}
        guild=ns(id=42,get_member=members.get);base=ns(db=db,tree=Tree(),client=ns(get_guild=lambda _:guild),GID=42)
        worker=notice.install(base)
        old={'portail':notice.CATALOG['portail']}
        for uid,enabled in ((1,True),(2,False),(3,True)):
            notice.set_enabled(db,42,uid,enabled)
            if uid!=3:notice.remember(db,42,uid,old)
        fake_i18n.dm.reset_mock()
        with patch.object(notice.asyncio,'sleep',new=AsyncMock()):
            await worker();await worker()
        self.assertEqual(fake_i18n.dm.await_count,1)
        self.assertEqual(fake_i18n.dm.await_args.args[0].id,1)
        e=fake_i18n.dm.await_args.kwargs['embed'];body='\n'.join(f['value'] for f in e.fields)
        for n in ('encyclopedie','monstre','objet','materiau'):self.assertIn('/'+n,body)
        self.assertIn(notice.RELEASE_NOTES,body)
        self.assertEqual(notice.current(db,42,1)[1],notice.catalogue(base))
        self.assertEqual(notice.current(db,42,2)[1],old)
    async def test_blocked_dm_not_repeated(self):
        db=sqlite3.connect(':memory:');self.addCleanup(db.close)
        member=ns(id=1,bot=False,guild_permissions=ns(manage_guild=True));g=ns(id=42,get_member=lambda _:member)
        base=ns(db=db,tree=Tree(),client=ns(get_guild=lambda _:g),GID=42)
        worker=notice.install(base);notice.set_enabled(db,42,1,True);notice.remember(db,42,1,{})
        fake_i18n.dm.reset_mock();fake_i18n.dm.side_effect=Forbidden()
        try:
            with patch.object(notice.asyncio,'sleep',new=AsyncMock()):await worker();await worker()
            self.assertEqual(fake_i18n.dm.await_count,1)
            self.assertEqual(db.execute('SELECT status FROM rebirth_dm_deliveries').fetchone()[0],'blocked')
        finally:fake_i18n.dm.side_effect=None

class NoticeTranslationTests(unittest.TestCase):
    def test_release_notes_and_usage_localized(self):
        from test_i18n import mod as locale, Embed as LocaleEmbed
        from copy import deepcopy
        after={n:notice.CATALOG[n] for n in ('encyclopedie','monstre','objet','materiau')}
        e=notice.updates_embed({},after)
        source=LocaleEmbed({'title':e.title,'description':e.description,'fields':deepcopy(e.fields),'footer':e.footer})
        for lang in ('US','JP'):
            out=locale.embed_copy(source,lang)
            self.assertNotEqual(out.fields[-1].value,notice.RELEASE_NOTES)
            for n,fr in after.items():
                self.assertIn('/'+n,out.fields[0].value)
                self.assertNotIn(fr,out.fields[0].value)
                self.assertNotEqual(locale.tr(fr,lang),fr)
