"""Smoke check with installed discord.py, no login, no network, in-memory DB."""
import asyncio
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import discord
from discord import app_commands
from geonet.editorial import rebirth_editorial as e
from geonet.editorial import rebirth_editorial_data as d

async def main():
    db=sqlite3.connect(':memory:')
    client=discord.Client(intents=discord.Intents.none())
    try:
        tree=app_commands.CommandTree(client)
        base=SimpleNamespace(GID=d.GUILD_ID,db=db,client=client,tree=tree)
        e.install(base)
        assert tree.get_command('editorial') and tree.get_command('salons')
        for room in d.ROOMS.values():
            for lang in ('FR','US','JP'):
                embed=e.embed_for(room,lang)
                assert len(embed)<=6000 and len(embed.description)<=4096
        guild=SimpleNamespace(id=d.GUILD_ID,owner_id=1,get_channel=lambda cid:None)
        i=SimpleNamespace(guild=guild,guild_id=d.GUILD_ID,user=SimpleNamespace(id=1),response=SimpleNamespace(send_message=AsyncMock(),edit_message=AsyncMock()))
        await tree.get_command('editorial').callback(i)
        view=i.response.send_message.call_args.kwargs['view']
        assert len(view.children)==1 and len(view.children[0].options)==9
        view.category=d.ROOMS['annonces']['category'];view.room='annonces';view.rebuild()
        assert any(c.label=='Confirmer publication / MAJ' and c.disabled for c in view.children if isinstance(c,discord.ui.Button))
        print('Archiviste : composants discord.py, catalogue et enregistrement des commandes OK ; aucun accès réseau.')
    finally:
        await client.close();db.close()

if __name__=='__main__': asyncio.run(main())
