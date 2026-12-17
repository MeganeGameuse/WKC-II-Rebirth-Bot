import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch

# Simulation locale, sans token et sans réseau.
class Embed:
    def __init__(self, **kw): self.kw = kw
    def set_footer(self, **kw): pass
fake = types.SimpleNamespace(Embed=Embed, AllowedMentions=types.SimpleNamespace(none=lambda: 'none'), app_commands=types.SimpleNamespace())
with patch.dict(sys.modules, {'discord': fake}):
    spec = importlib.util.spec_from_file_location('tuto_under_test', pathlib.Path(__file__).resolve().parents[1]/'geonet/tutorials/rebirth_tutoriels.py')
    tuto = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tuto)

def ns(**kw): return types.SimpleNamespace(**kw)

def fixture(active=(), archived=(), require_tag=False, tags=()):
    thread = ns(name=tuto.TITLE, parent_id=tuto.FORUM_ID, jump_url='test')
    async def archives(**kw):
        for item in archived: yield item
    guild = ns(active_threads=AsyncMock(return_value=list(active)))
    forum = ns(id=tuto.FORUM_ID, archived_threads=archives, flags=ns(require_tag=require_tag), available_tags=tags, create_thread=AsyncMock(return_value=ns(thread=thread)))
    return guild, forum, thread

class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_publish(self):
        guild, forum, thread = fixture()
        self.assertEqual(await tuto.publish(guild, forum), (thread, True))
        forum.create_thread.assert_awaited_once()
        self.assertEqual(forum.create_thread.call_args.kwargs['allowed_mentions'], 'none')
    async def test_active_duplicate(self):
        old = ns(name=tuto.TITLE, parent_id=tuto.FORUM_ID)
        g,f,_ = fixture(active=[old]); self.assertEqual(await tuto.publish(g,f),(old,False)); f.create_thread.assert_not_awaited()
    async def test_archived_duplicate(self):
        old = ns(name='[TUTO 01] Ancien titre')
        g,f,_=fixture(archived=[old]); self.assertEqual(await tuto.publish(g,f),(old,False)); f.create_thread.assert_not_awaited()
    async def test_other_forum(self):
        g,f,t=fixture(active=[ns(name=tuto.TITLE,parent_id=1)]); self.assertEqual(await tuto.publish(g,f),(t,True))
    async def test_required_tag(self):
        tag=ns(name='Tuto',moderated=False); g,f,_=fixture(require_tag=True,tags=[tag]); await tuto.publish(g,f); self.assertEqual(f.create_thread.call_args.kwargs['applied_tags'],[tag])
    async def test_missing_tag(self):
        g,f,_=fixture(require_tag=True); 
        with self.assertRaises(ValueError): await tuto.publish(g,f)
        f.create_thread.assert_not_awaited()
    async def test_scan_failure(self):
        g,f,_=fixture(); g.active_threads.side_effect=RuntimeError('test');
        with self.assertRaises(RuntimeError): await tuto.publish(g,f)
        f.create_thread.assert_not_awaited()
    def test_auth(self):
        g=ns(id=tuto.GUILD_ID,owner_id=1); user=ns(id=2,guild_permissions=ns(administrator=False)); i=ns(guild=g,user=user)
        self.assertFalse(tuto.authorized(i)); user.guild_permissions.administrator=True; self.assertTrue(tuto.authorized(i)); g.id=1; self.assertFalse(tuto.authorized(i))
    def test_embed_limits(self):
        self.assertLessEqual(len(tuto.DESCRIPTION),4096); self.assertLessEqual(len(tuto.TITLE),100)

    async def test_tuto_2_independent(self):
        old = ns(name=tuto.TITLE, parent_id=tuto.FORUM_ID)
        g,f,_=fixture(active=[old],archived=[old]); await tuto.publish(g,f,2)
        kw=f.create_thread.call_args.kwargs
        self.assertEqual(kw['name'],tuto.TITLE_2)
        self.assertEqual(kw['embed'].kw['description'],tuto.DESCRIPTION_2)
        self.assertEqual(kw['allowed_mentions'],'none')

    async def test_tuto_2_active_duplicate(self):
        old=ns(name=tuto.TITLE_2,parent_id=tuto.FORUM_ID)
        g,f,_=fixture(active=[old]); self.assertEqual(await tuto.publish(g,f,2),(old,False)); f.create_thread.assert_not_awaited()

    async def test_tuto_2_archived_duplicate(self):
        old=ns(name='[TUTO 02] Titre modifié')
        g,f,_=fixture(archived=[old]); self.assertEqual(await tuto.publish(g,f,2),(old,False)); f.create_thread.assert_not_awaited()

    async def test_tuto_1_ignores_tuto_2(self):
        old=ns(name=tuto.TITLE_2,parent_id=tuto.FORUM_ID)
        g,f,_=fixture(active=[old]); await tuto.publish(g,f); self.assertEqual(f.create_thread.call_args.kwargs['name'],tuto.TITLE)

    def test_tuto_2_limits(self):
        self.assertLessEqual(len(tuto.DESCRIPTION_2),4096)
        self.assertLessEqual(len(tuto.TITLE_2),100)
        self.assertIn('BCJS30042',tuto.DESCRIPTION_2)

    def test_blus_required_now(self):
        self.assertIn('`BLUS30784` : version américaine à installer pour le moment.', tuto.DESCRIPTION_2)
        self.assertIn('numéro de série est `BLUS30784`', tuto.DESCRIPTION_2)
        self.assertIn('N’installe pas la mise à jour JAP 1.15 sur la BLUS30784', tuto.DESCRIPTION_2)

    async def test_update_own_message(self):
        msg=ns(author=ns(id=42),embeds=[ns(title='⚜️ ARCHIVES ROYALES — TUTORIEL 02')],edit=AsyncMock())
        thread=ns(id=99,archived=False,locked=False,fetch_message=AsyncMock(return_value=msg))
        await tuto.update_existing(thread,42)
        thread.fetch_message.assert_awaited_once_with(99)
        self.assertEqual(msg.edit.call_args.kwargs['embed'].kw['description'],tuto.DESCRIPTION_2)
        self.assertEqual(msg.edit.call_args.kwargs['allowed_mentions'],'none')

    async def test_update_refuses_other_author_or_marker(self):
        for author, title in [(43,'⚜️ ARCHIVES ROYALES — TUTORIEL 02'),(42,'Autre message')]:
            msg=ns(author=ns(id=author),embeds=[ns(title=title)],edit=AsyncMock())
            thread=ns(id=99,archived=False,locked=False,fetch_message=AsyncMock(return_value=msg))
            with self.assertRaises(ValueError): await tuto.update_existing(thread,42)
            msg.edit.assert_not_awaited()

    async def test_update_refuses_archived_or_locked(self):
        for archived, locked in [(True,False),(False,True)]:
            thread=ns(id=99,archived=archived,locked=locked,fetch_message=AsyncMock())
            with self.assertRaises(ValueError): await tuto.update_existing(thread,42)
            thread.fetch_message.assert_not_awaited()
