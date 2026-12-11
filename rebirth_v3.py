"""Opt-in V3.0 beta launcher. Keeps the deployed V2.8 bot unchanged."""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from rebirth_v3_storage import backup, migrate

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
    saved=backup(expected)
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
from rebirth_v3_ui import install
original_setup = legacy.client.setup_hook
async def setup_v3():
    await original_setup()
    install(legacy)
legacy.client.setup_hook = setup_v3
legacy.client.run(legacy.TOKEN,log_level=30)
if legacy.failed:
    raise SystemExit(1)
