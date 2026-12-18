"""Opt-in V3.0 beta launcher. Keeps the deployed V2.8 bot unchanged."""
import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
from geonet.core.rebirth_v3_storage import backup, migrate

BASE=Path(__file__).resolve().parent
load_dotenv(BASE/'.env')
mount=os.getenv('RAILWAY_VOLUME_MOUNT_PATH')
if os.getenv('RAILWAY_ENVIRONMENT_ID') and not mount:
    raise SystemExit('V3 : volume Railway absent, arrêt de protection.')
expected=(Path(mount) if mount else BASE)/'community.sqlite3'
# Preserve the existing database before importing legacy bot (which opens SQLite).
if len(sys.argv)!=1:
    raise SystemExit('Utilisation : python rebirth_v3.py')
try:
    saved=backup(expected, automatic=True)
except Exception as exc:
    raise SystemExit(f'V3 : sauvegarde préalable impossible : {exc}')
print(f'V3 : sauvegarde SQLite créée : {saved.name}',flush=True)
sys.argv=[str(BASE/'bot.py'),'run']
import bot as legacy
actual=Path(legacy.db.execute('PRAGMA database_list').fetchone()[2]).resolve()
if actual!=expected.resolve():
    legacy.db.close()
    raise SystemExit(f'V3 : le bot V2.8 ouvre {actual}, et non {expected}. Corriger le chemin SQLite avant de continuer.')
migrate(legacy.db)
import geonet.localization.rebirth_i18n as i18n
from geonet.core.rebirth_v3_ui import install
from geonet.core.rebirth_notifications import install as install_notifications
import asyncio
original_setup = legacy.client.setup_hook
original_ready = legacy.client.on_ready
original_join = legacy.client.on_member_join
from geonet.community.rebirth_community import welcome
from geonet.community.rebirth_multijoueur import install as install_center
from geonet.tutorials.rebirth_tutoriels import install as install_tutoriels
from geonet.encyclopedia.rebirth_encyclopedie import install as install_encyclopedia
from geonet.encyclopedia.rebirth_equipement import install as install_equipment
from geonet.support.rebirth_dons import install as install_dons
from geonet.encyclopedia.rebirth_monster_photos import install as install_monster_photos
from geonet.core.rebirth_reactions import sync_existing_roles, install_sync_command
from geonet.editorial.rebirth_editorial import install as install_editorial
reaction_lock = asyncio.Lock()
reaction_sync_done = False
original_reaction_add = legacy.client.on_raw_reaction_add
original_reaction_remove = legacy.client.on_raw_reaction_remove
async def reaction_add_v3(payload):
    async with reaction_lock:
        await original_reaction_add(payload)
async def reaction_remove_v3(payload):
    async with reaction_lock:
        await original_reaction_remove(payload)
logging.basicConfig(level=logging.INFO)
expiration_task = None
expiration_worker = None
center_task = None
center_worker = None
dons_worker = None
dons_task = None
notification_task = None
deliver_updates = None
async def setup_v3():
    global deliver_updates, expiration_worker, center_worker, dons_worker
    await original_setup()
    i18n.configure(legacy)
    expiration_worker = install(legacy)
    center_worker = install_center(legacy)
    deliver_updates = install_notifications(legacy)
    install_sync_command(legacy, reaction_lock)
    install_tutoriels(legacy)
    install_monster_photos(legacy)
    install_encyclopedia(legacy)
    install_equipment(legacy)
    dons_worker = install_dons(legacy)
    install_editorial(legacy)
    i18n.install_retrofit(legacy)
    i18n.install_legacy_views(legacy)
    # Localize legacy command replies without replacing bot.py or the Railway storage path.
    async def localized_reply(i,t,private=True):
        return await i18n.send(i,t[:1900],ephemeral=private,allowed_mentions=legacy.discord.AllowedMentions.none())
    legacy.reply=localized_reply
async def ready_v3():
    global notification_task, expiration_task, reaction_sync_done, center_task, dons_task
    await original_ready()
    if legacy.failed or legacy.client.is_closed():
        return
    async with reaction_lock:
        if not reaction_sync_done:
            try:
                await sync_existing_roles(legacy)
                reaction_sync_done = True
            except Exception:
                logging.exception("Synchronisation des réactions interrompue ; vérifier les panneaux et relancer /sync_roles")
    if center_task is None or center_task.done():
        center_task = asyncio.create_task(center_worker())
    if dons_task is None or dons_task.done():
        dons_task = asyncio.create_task(dons_worker())
    if notification_task is not None:
        return
    if expiration_task is None or expiration_task.done():
        expiration_task = asyncio.create_task(expiration_worker())
    if deliver_updates is not None:
        notification_task = asyncio.create_task(deliver_updates())
async def join_v3(member):
    try:
        await original_join(member)  # Existing entry-role behavior, not a configuration change.
    except Exception:
        logging.exception("Attribution du rôle d’entrée existant impossible")
    await welcome(legacy, member)
legacy.client.on_raw_reaction_add = reaction_add_v3
legacy.client.on_raw_reaction_remove = reaction_remove_v3
legacy.client.on_member_join = join_v3
legacy.client.setup_hook = setup_v3
legacy.client.on_ready = ready_v3
legacy.client.run(legacy.TOKEN,log_level=30)
if legacy.failed:
    raise SystemExit(1)
