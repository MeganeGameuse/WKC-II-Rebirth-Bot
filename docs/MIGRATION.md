# Migration du dépôt réel — cf7be5dcf76bbac20d63bbcc7c44010e2a761f5b

Cette archive est une arborescence complète, pas un patch à superposer. La migration locale doit supprimer les anciens emplacements après avoir installé leurs équivalents. Ne jamais supprimer des fichiers dans main avant d'avoir préparé une branche complète. Le lanceur Railway demeure `python rebirth_v3.py`. Aucun changement du volume ni des variables.

## Anciens chemins à retirer après migration

- `CORRECTIF-ENCYCLOPEDIE.md`
- `INSTALLATION-ENCYCLOPEDIE.md`
- `INSTALLATION-MULTILINGUE.md`
- `INSTALLATION-PHOTOS-BESTIAIRE.md`
- `INSTALLATION-REMPLACEMENT-PHOTOS.md`
- `INSTALLATION-SOUTIEN.md`
- `SHA256.txt`
- `balastor.json`
- `build_game_db.py`
- `drops.csv`
- `manifest.json`
- `monstres.csv`
- `pv_base.csv`
- `rebirth_builds.py`
- `rebirth_builds_data.py`
- `rebirth_community.py`
- `rebirth_distinctions.py`
- `rebirth_distinctions_data.py`
- `rebirth_dons.py`
- `rebirth_dons_data.py`
- `rebirth_encyclopedie.py`
- `rebirth_encyclopedie_data.py`
- `rebirth_game.db`
- `rebirth_i18n.py`
- `rebirth_i18n_catalog.tsv`
- `rebirth_i18n_rules.py`
- `rebirth_i18n_welcome.py`
- `rebirth_langues.py`
- `rebirth_langues_data.py`
- `rebirth_monster_photos.py`
- `rebirth_monster_photos_data.py`
- `rebirth_multijoueur.py`
- `rebirth_multijoueur_data.py`
- `rebirth_notifications.py`
- `rebirth_players.py`
- `rebirth_reactions.py`
- `rebirth_tutoriels.py`
- `rebirth_tutoriels_traductions.py`
- `rebirth_v3_storage.py`
- `rebirth_v3_ui.py`
- `test_builds.py`
- `test_distinctions.py`
- `test_dons.py`
- `test_encyclopedie.py`
- `test_encyclopedie_polish.py`
- `test_horaires.py`
- `test_i18n.py`
- `test_langues.py`
- `test_monster_photos.py`
- `test_multijoueur.py`
- `test_storage.py`
- `test_tutoriels.py`
- `validation.json`

Le doublon `test_storage.py` à la racine est supprimé ; `tests/test_storage.py` est conservé et adapté aux nouveaux imports. Tous les autres anciens chemins correspondent à des fichiers déplacés. Le README racine devient le README du bot ; le README Balastor d'origine est dans `data/sources/balastor/`.

## Contrôles

- 159 tests unittest attendus (interfaces Discord simulées).
- Compilation Python réussie.
- Reconstruction : comparaison intégrale des schémas et lignes, contrôle d’intégrité et clés étrangères ; les octets du fichier peuvent varier selon SQLite.
- Fichiers sources Balastor : 7 empreintes vérifiées.
- `bot.py` et catalogue TSV conservés octet pour octet.
- Déploiement réel Railway non testé.

## Windows

Avant la migration : `python -m pip install tzdata`. La dépendance est également déclarée dans requirements.txt. Le test SQLite vérifie la totalité du schéma et des lignes, sans imposer une disposition physique identique.
