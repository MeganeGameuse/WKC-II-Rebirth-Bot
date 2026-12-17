import sqlite3, unittest
from datetime import datetime, timezone
from unittest.mock import patch
import geonet.support.rebirth_dons_data as d

class DonationsTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');d.migrate(self.db)
    def tearDown(self):self.db.close()
    def payment(self,ref='ABC123456789',uid=2,gid=1,paid='2026-01-03',gross=1000,fee=50):
        return d.record(self.db,gid,uid,ref,paid,gross,fee,99)
    def test_default_and_month(self):
        self.assertEqual(d.goal(self.db,1,'2026-01'),10000)
        self.assertEqual(d.month(datetime(2026,1,31,23,30,tzinfo=timezone.utc)),'2026-02')
    def test_goal_history(self):
        with patch.object(d,'month',return_value='2026-01'):d.set_goal(self.db,1,12000)
        with patch.object(d,'month',return_value='2026-02'):d.set_goal(self.db,1,8000)
        self.assertEqual(d.goal(self.db,1,'2026-01'),12000)
        self.assertEqual(d.goal(self.db,1,'2026-03'),8000)
        self.assertEqual(d.goal(self.db,2,'2026-03'),10000)
    def test_money(self):
        self.assertEqual(d.cents('0,01'),1);self.assertEqual(d.cents('100.00'),10000);self.assertEqual(d.cents('0',True),0)
        for s in ['nan','1e3','1.001','-1','0','abc','12345678']:
            with self.assertRaises(ValueError):d.cents(s)
    def test_net_and_duplicate(self):
        self.assertTrue(self.payment());self.assertFalse(self.payment(ref='abc123456789',uid=3))
        self.assertEqual(d.totals(self.db,1,'2026-01'),dict(gross=1000,fee=50,count=1,refund=0,net=950,goal=10000))
        self.assertEqual(d.history(self.db,1,3),[])
    def test_month_scope(self):
        self.payment();self.payment(ref='ABC123456790',paid='2026-02-01')
        self.assertEqual(d.totals(self.db,1,'2026-01')['net'],950);self.assertEqual(d.totals(self.db,1,'2026-02')['net'],950)
        self.assertEqual(d.totals(self.db,2,'2026-01')['net'],0)
    def test_refund_next_month(self):
        self.payment();self.assertEqual(d.refund(self.db,1,'ABC123456789','REF123456789','2026-02-01',300,False,99),2)
        self.assertEqual(d.totals(self.db,1,'2026-01')['net'],950);self.assertEqual(d.totals(self.db,1,'2026-02')['net'],-300)
        self.assertIsNone(d.refund(self.db,1,'ABC123456789','REF123456789','2026-02-01',300,False,99))
        self.assertTrue(d.eligible(self.db,1,2))
    def test_full_refund(self):
        self.payment();d.set_visible(self.db,1,2,True);self.assertTrue(d.public_badge(self.db,1,2))
        d.refund(self.db,1,'ABC123456789','REF123456789','2026-01-04',1000,True,99)
        self.assertFalse(d.public_badge(self.db,1,2));self.assertEqual(d.totals(self.db,1,'2026-01')['net'],-50)
        self.payment(ref='ABC123456790');self.assertTrue(d.public_badge(self.db,1,2))
    def test_refund_validation(self):
        self.payment()
        for dt,n in [('2026-01-02',10),('2026-01-04',1001),('2026-01-04',0)]:
            with self.assertRaises(ValueError):d.refund(self.db,1,'ABC123456789','REF123456789',dt,n,False,99)
    def test_privacy(self):
        self.payment();self.assertTrue(d.eligible(self.db,1,2));self.assertFalse(d.public_badge(self.db,1,2))
        d.set_visible(self.db,1,2,True);self.assertTrue(d.public_badge(self.db,1,2));self.assertFalse(d.public_badge(self.db,2,2))
        d.set_visible(self.db,1,2,False);self.assertFalse(d.public_badge(self.db,1,2))
    def test_hash_and_no_plaintext(self):
        self.payment();self.assertNotIn('ABC123456789','\n'.join(self.db.iterdump()))
    def test_invalid_payments(self):
        for kw in [dict(gross=100,fee=100),dict(fee=-1),dict(paid='2099-01-01'),dict(ref='a')]:
            with self.assertRaises(ValueError):self.payment(**kw)
    def test_link(self):
        self.assertEqual(d.paypal_url(''),'');self.assertEqual(d.paypal_url('https://paypal.me/Rebirth/'),'https://paypal.me/Rebirth')
        for url in ['http://paypal.me/Rebirth','https://paypal.me.evil.org/Rebirth','https://paypal.me@evil.org/Rebirth','https://paypal.me/Rebirth/100','https://paypal.me/Rebirth?x=1']:
            with self.assertRaises(ValueError):d.paypal_url(url)
    def test_config_persistent(self):
        d.set_config(self.db,1,10,20,30);d.migrate(self.db);self.assertEqual(d.config(self.db,1),(10,20,30));self.assertEqual(d.config(self.db,2),(None,None,None))
    def test_migrate_preserves_ledger(self):
        self.payment();d.migrate(self.db);self.assertEqual(d.totals(self.db,1,'2026-01')['net'],950)
    def test_badge_legacy_db(self):
        other=sqlite3.connect(':memory:');self.assertFalse(d.public_badge(other,1,2));other.close()

# Lightweight Discord substitute for rendering/command-registration checks.
import importlib.util, pathlib, sys, types, os
from test_encyclopedie import Embed, View, Component, ns
class Tree:
    def __init__(self):self.commands={}
    def command(self,name,**kwargs):
        def deco(fn):self.commands[name]=fn;return fn
        return deco
class Client:
    def __init__(self):self.views=[]
    def add_view(self,v):self.views.append(v)
class SupportUITests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');d.migrate(self.db)
        self.fake=ns(Embed=Embed,ui=ns(View=View,Button=Component),ButtonStyle=ns(secondary=2),Interaction=object,Member=object,app_commands=ns(default_permissions=lambda **kw:lambda f:f))
        path=pathlib.Path(__file__).resolve().parents[1]/'geonet/support/rebirth_dons.py'
        with patch.dict(sys.modules,{'discord':self.fake,'geonet.localization.rebirth_langues':ns(language_for=lambda b,i:'JP')}):
            spec=importlib.util.spec_from_file_location('support_ui_test',path);self.mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(self.mod)
    def tearDown(self):self.db.close()
    def test_panels_all_languages(self):
        for lang in ('FR','US','JP'):
            e=self.mod.panel(self.db,1,lang,'');self.assertIn('100.00 €',e.fields[0]['value']);self.assertIn(self.mod.t(lang)['unconfigured'],e.fields[2]['value']);self.assertIn('Codex',e.description);self.assertLess(len(e.description)+sum(len(f['value'])+len(f['name']) for f in e.fields),6000)
            self.assertEqual(len(self.mod.history_embed(self.db,1,lang).fields),12)
    def test_personal_scope(self):
        d.record(self.db,1,2,'PAYMENT12345','2026-01-03',1000,50,99)
        self.assertIn('10.00 €',self.mod.personal(self.db,1,2,'FR').description)
        self.assertEqual(self.mod.personal(self.db,1,3,'FR').description,self.mod.t('FR')['empty'])
    def test_install_registers_without_discord_mutation(self):
        base=ns(db=self.db,tree=Tree(),client=Client(),GID=1)
        with patch.dict(os.environ,{'REBIRTH_PAYPAL_ME':''}):worker=self.mod.install(base)
        self.assertTrue(callable(worker));self.assertEqual(len(base.tree.commands),10)
        self.assertEqual(len(base.client.views[0].children),6)
        self.assertIsNone(d.config(self.db,1)[0])
    def test_link_configured(self):
        base=ns(db=self.db,tree=Tree(),client=Client(),GID=1)
        with patch.dict(os.environ,{'REBIRTH_PAYPAL_ME':'https://paypal.me/Rebirth'}):self.mod.install(base)
        self.assertEqual([x.url for x in base.client.views[0].children if hasattr(x,'url')],['https://paypal.me/Rebirth'])
    def test_year_boundary(self):self.assertEqual(self.mod.previous('2026-01'),'2025-12')
