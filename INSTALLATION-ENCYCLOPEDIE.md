# GeoNetCompanion — Encyclopédie royale : premier lot Balastor

Mise à jour cumulative basée sur `WKC-Rebirth-Internationalisation-Cumulative.zip` (et non sur le dépôt GitHub en production, non consulté).

## Installation

1. Faire `/backup` et conserver une copie privée du commit courant et du volume Railway.
2. Si l'internationalisation cumulative a **déjà été installée**, remplacer uniquement `rebirth_v3.py` et `rebirth_v3_ui.py`, puis ajouter `rebirth_encyclopedie.py`, `rebirth_encyclopedie_data.py`, `rebirth_game.db`, `tests/test_encyclopedie.py`, `tools/build_game_db.py`, le dossier `encyclopedie_sources/` et ce document. Si elle n'a pas été installée, extraire toute l'archive à la racine du dépôt en conservant les fichiers existants non inclus. Ne pas remplacer `bot.py`, `rebirth_textes.py`, `.env` ou les données utilisateurs. Vérifier le diff Git avant commit si des modifications locales existent.
3. Vérifier que `rebirth_game.db` est bien suivi par Git (si ignoré, `git add -f rebirth_game.db`). La base de jeu doit être à côté des modules Python, pas sur le volume communautaire. Ne jamais ajouter `community.sqlite3` ni les sauvegardes au dépôt.
4. Commit : `GeoNet - Encyclopedie royale Balastor` ; laisser Railway redéployer. Commande de démarrage inchangée : `python rebirth_v3.py`.
5. Tester `/encyclopedie`, `/monstre`, `/objet`, `/materiau`, et la destination Encyclopédie du portail. L'ancien panneau du portail conserve son identifiant ; aucun nouveau post public n'est requis.

## Commandes de test

- `/encyclopedie` : accueil, liste des monstres, des objets référencés et zone f02.
- `/encyclopedie nom:vespide` : recherche partielle dans les trois langues.
- `/monstre nom:vespide géante niveau:5` : 60 PV de base pour le profil 27400A4E.
- `/monstre nom:Kibble niveau:5` : profils distincts, pas de fusion arbitraire.
- `/objet nom:Fleur de maka` : Kibble, table DF1DE540, contexte qs1001 uniquement.
- `/materiau nom:Pollen jaune` : sources de butin référencées dans le lot.
- Saisie en anglais ou japonais également possible ; les suggestions Discord renvoient les identifiants internes, indépendamment de la langue de saisie.
- Dans une fiche, choisir un objet ou un monstre lié via le menu. Les boutons FR/EN/JP changent uniquement l'interface privée ; le bouton Ma langue réapplique la préférence de `/moi` ou le rôle/locale selon le moteur existant.

## Données et limites

8 monstres, 94 identifiants d'objets distincts (sans typologie d'équipement fiable), 27 définitions de groupes (22 scénario, 5 locales), 8 profils, 92 courbes, 570 lignes de PV, 7 tables et 162 références de drops, une zone. Les trois comparaisons de payloads US 01.01 et JAP 01.15 sont rapportées comme identiques par l'export Codex. Cela ne prouve pas l'égalité de l'ensemble des jeux ni des règles d'apparition. Le calcul des PV provient des profils et ne prouve pas un niveau de rencontre. Les valeurs de drops ne sont pas interprétées en pourcentages, quantités ou tiers. La présence d'un objet dans une table n'est pas une garantie de disponibilité en jeu. Les armes, armures, recettes et autres zones ne sont pas couvertes. Le nom japonais de la zone n'est pas fourni : l'interface JP affiche Balastor Plain (f02). Les données sources sont intactes dans `encyclopedie_sources/balastor/`. Garder le dépôt privé et vérifier les droits de redistribution avant publication des données extraites.

## Base indépendante et reconstruction

`rebirth_game.db` est ouverte exclusivement en lecture seule par le bot. Elle est distincte de `community.sqlite3`. Aucun schéma de la base communautaire n'est ajouté par ce module. Le script `python tools/build_game_db.py` reconstruit uniquement ce lot et vérifie les empreintes des fichiers, les correspondances JSON/CSV des drops, les noms, l'intégrité et les références. Ne pas utiliser ce script pour fusionner d'autres lots : prévoir une évolution du schéma/importateur lors de leur réception. Le modèle de données et l'UI sont actuellement limités à f02.

## Validation

110 tests locaux réussis (95 précédents + 15 nouveaux), compilation Python et intégrité SQLite. Les anciens tests ont utilisé le fichier de référence `rebirth_textes.py` issu du ZIP V2.8, non inclus dans la mise à jour. Les nouveaux tests UI utilisent un double de Discord : aucune connexion réelle à Discord ou Railway, aucun test de jeu. Aucun changement de rôle, permission, salon ou message public par le module. Les commandes et composants Discord doivent être validés en production. En cas de retour arrière, restaurer le commit précédent sans écraser la base communautaire.
