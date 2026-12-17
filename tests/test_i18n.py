import asyncio
import copy
import importlib.util
import pathlib
import sqlite3
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch

from geonet.localization.rebirth_langues_data import migrate_preferences, ROLE_LANG
from geonet.localization.rebirth_i18n_rules import matches_rules, RULE_TRANSLATIONS
from rebirth_textes import RULES


def ns(**kw): return types.SimpleNamespace(**kw)
class Embed:
    def __init__(self, data): self.data=data
    def to_dict(self): return self.data  # deliberately shared, to detect source mutation
    @classmethod
    def from_dict(cls,d): return cls(d)
    @property
    def fields(self): return [ns(**f) for f in self.data.get('fields',[])]
    @property
    def description(self): return self.data.get('description')
    @property
    def title(self): return self.data.get('title')
    def __len__(self): return len(str(self.data))
class Button:
    def __init__(self,**kw): self.__dict__.update(kw)
class View:
    def __init__(self,timeout=None): self.timeout=timeout; self.children=[]
    def add_item(self,item): self.children.append(item)
    def remove_item(self,item): self.children.remove(item)
fake=ns(Embed=Embed,ui=ns(View=View,Button=Button),ButtonStyle=ns(secondary=2),AllowedMentions=ns(none=lambda:'none'),app_commands=ns())
with patch.dict(sys.modules,{'discord':fake}):
    spec=importlib.util.spec_from_file_location('i18n_test',pathlib.Path(__file__).resolve().parents[1]/'geonet/localization/rebirth_i18n.py')
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
FR,US,JP=ROLE_LANG.keys()


class I18nTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.execute("CREATE TABLE rebirth_player_extra(uid INTEGER PRIMARY KEY,language TEXT,timezone TEXT,private INTEGER)")
        migrate_preferences(self.db)
        self.base=ns(db=self.db,GID=123,client=ns(user=ns(id=77)))
        mod.configure(self.base)
    def tearDown(self): self.db.close(); mod.configure(None)
    def interaction(self,role=US,uid=4,private=True,gid=123):
        return ns(guild_id=gid, user=ns(id=uid,roles=[ns(id=role)]),locale='fr',
                  channel=ns(permissions_for=lambda _:ns(view_channel=True)),
                  message=ns(author=ns(id=77),flags=ns(ephemeral=private),embeds=[]),
                  response=ns(send_message=AsyncMock(),edit_message=AsyncMock(),send_modal=AsyncMock()),
                  followup=ns(send=AsyncMock()))
    def profile(self):
        return Embed({'title':'⚜️ Player','description':'Registre royal des aventuriers','fields':[{'name':'🗡️ Arme / spécialité','value':'Toutes','inline':True},{'name':'🏆 Rang GR','value':'31','inline':True},{'name':'📜 Présentation','value':'Aucun résultat','inline':False}]})
    def test_explicit_and_role(self):
        self.assertEqual(mod.language(self.interaction(JP).user),'JP')
        self.db.execute("INSERT INTO rebirth_player_extra VALUES(4,'FR','',0,1)")
        self.assertEqual(mod.language(self.interaction(JP).user),'FR')
    def test_source_and_user_content_preserved(self):
        source=self.profile(); original=copy.deepcopy(source.data)
        out=mod.embed_copy(source,'JP')
        self.assertEqual(out.title,'⚜️ Player'); self.assertEqual(out.fields[0].value,'Toutes'); self.assertEqual(out.fields[2].value,'Aucun résultat'); self.assertEqual(out.fields[1].value,'31')
        self.assertEqual(out.fields[1].name,'🏆 ギルドランクGR'); self.assertEqual(source.data,original)
    def test_guide_commands_preserved(self):
        e=Embed({'title':'📖 Le grimoire de GeoNet','fields':[{'name':'👤 Personnage et navigation','value':'**/portail** — Ouvre le menu interactif GeoNet depuis un salon accessible.','inline':False}]})
        result=mod.embed_copy(e,'US');self.assertIn('**/portail** — Open the interactive GeoNet menu',result.fields[0].value)
    def test_board_dynamic(self):
        e=Embed({'title':'⚔️ Centre multijoueur GeoNet','fields':[{'name':'🟢 Disponibles pour jouer (1)','value':'<@123> · jusqu’à <t:10:t>'},{'name':'⚔️ #12 — Farm Vellgander','value':'**RPCS3** · GR 31+ · **1/6** · 🟢 Places disponibles\n<t:20:F>\nVersion : BLUS30784\n[Ouvrir l’annonce](https://discord.com/channels/1/2/3)'}]})
        out=mod.embed_copy(e,'US'); self.assertEqual(out.fields[0].name,'🟢 Available to play (1)');self.assertIn('until <t:10:t>',out.fields[0].value); self.assertIn('[Open announcement](https://discord.com/channels/1/2/3)',out.fields[1].value);self.assertEqual(out.fields[1].name,'⚔️ #12 — Farm Vellgander')
    def test_rule_source_guard(self):
        self.assertTrue(matches_rules(RULES));self.assertFalse(matches_rules(RULES+' changed'))
        self.assertTrue(all(len(x)<=4096 for x in RULE_TRANSLATIONS.values()))
        e=Embed({'title':'📜 Règlement officiel de la communauté Rebirth','description':RULES})
        self.assertEqual(mod.embed_copy(e,'US').description,RULE_TRANSLATIONS['US'])
    def test_option_value_and_modal_inputs(self):
        option=ns(label='Toutes',value='Toutes'); item=ns(placeholder='🎮 Filtrer par plateforme',options=[option]);v=View();v.add_item(item)
        mod.view_in_language(v,'US');self.assertEqual(option.label,'All');self.assertEqual(option.value,'Toutes')
    async def test_private_automatic_and_explicit(self):
        i=self.interaction(JP); source=self.profile()
        await mod.send(i,embed=source,ephemeral=True)
        args=i.response.send_message.call_args.kwargs;self.assertEqual(args['embed'].fields[1].name,'🏆 ギルドランクGR')
        b=args['view'].children[2];self.assertTrue(b.custom_id.endswith(':US'))
        await b.callback(i);self.assertEqual(i.response.send_message.call_args.kwargs['embeds'][0].fields[1].name,'🏆 Guild rank GR')
        stranger=self.interaction(US,uid=5);await b.callback(stranger);self.assertNotIn('embeds',stranger.response.send_message.call_args.kwargs)
    async def test_public_original_and_controls(self):
        i=self.interaction(JP,private=False);source=self.profile();view=View();original=Button(custom_id='session:join',label='Rejoindre',row=0);view.add_item(original)
        mod.add_public_buttons(self.base,view,'session')
        await mod.send(i,embed=source,view=view)
        self.assertEqual(i.response.send_message.call_args.kwargs['embed'].fields[1].name,'🏆 Rang GR'); self.assertEqual(view.children[0].label,'Rejoindre');self.assertEqual(len(view.children),5)
        i.message.embeds=[source];await view.children[-1].callback(i);self.assertTrue(i.response.send_message.call_args.kwargs['ephemeral']);self.assertEqual(i.response.send_message.call_args.kwargs['embeds'][0].fields[1].name,'🏆 ギルドランクGR')
    async def test_private_no_file_or_overflow_controls(self):
        i=self.interaction();view=View();view.add_item(Button(row=4,custom_id='occupied'))
        await mod.send(i,embed=self.profile(),view=view,ephemeral=True);self.assertEqual(len(view.children),1)
        await mod.send(i,embed=self.profile(),file=object(),ephemeral=True);self.assertNotIn('view',i.response.send_message.call_args.kwargs)
    async def test_modal_translated_not_defaults(self):
        i=self.interaction(JP);f=ns(title='⚔️ Organiser une expédition',children=[ns(label='Heure locale (21h30 ou 21:30)',placeholder='21h30',default='21h30')]); await mod.modal(i,f)
        self.assertIn('現地時刻',f.children[0].label); self.assertEqual(f.children[0].default,'21h30')
    async def test_public_denied_no_leak(self):
        i=self.interaction(JP,gid=999);view=View();mod.add_public_buttons(self.base,view,'portal');i.message.embeds=[self.profile()]
        await view.children[0].callback(i); self.assertNotIn('embeds',i.response.send_message.call_args.kwargs)
    async def test_private_dm_preference(self):
        member=self.interaction(JP).user;member.send=AsyncMock();await mod.dm(member,embed=self.profile());self.assertEqual(member.send.call_args.kwargs['embed'].fields[1].name,'🏆 ギルドランクGR')
    def test_multilingual_departure_inputs(self):
        from datetime import datetime, timezone
        from geonet.core.rebirth_v3_storage import parse_departure
        now=datetime(2026,12,14,12,tzinfo=timezone.utc).timestamp()
        for alias in ('tomorrow 21:30','明日 21:30','明日21:30'):
            self.assertEqual(parse_departure(alias,'Europe/Paris',now),parse_departure('demain 21:30','Europe/Paris',now))
        self.assertEqual(parse_departure('今すぐ','Asia/Tokyo',now),int(now))
    def test_catalogue_nonempty_and_preserves_known_ids(self):
        self.assertGreaterEqual(len(mod.CAT),400)
        self.assertEqual(mod.fixed('⚔️ Expédition publiée : https://discord.com/channels/1/2/3','JP'),'⚔️ 遠征を投稿しました：https://discord.com/channels/1/2/3')
        self.assertEqual(mod.tr('BLUS30784','JP'),'BLUS30784')
